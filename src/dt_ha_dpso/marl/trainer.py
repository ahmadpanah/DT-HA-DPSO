"""Algorithm 2: Feudal counterfactual MARL training loop.

Per slot: ISAC/NDT sync -> (macro-step) manager decision -> worker maneuvers ->
DT-HA-DPSO inner loop -> rewards -> replay -> worker/manager/NDT updates.
"""

from __future__ import annotations

import copy
import math
from dataclasses import dataclass
from typing import Callable

import numpy as np
import torch
from torch.nn import functional as F

from ..config import Config, N_SLICES
from ..digital_twin import DigitalTwin, kinematic_mse, predict
from ..dpso import DTHADPSO
from ..env import NetworkEnv
from ..power import non_propulsion_power
from ..system import jain_index
from ..variants import PROPOSED, STATIC_SLICES, Variant
from .agents import ManagerAgent, WorkerAgents


def _raw_isac_lookahead(pos_hist: np.ndarray, snr_hist: np.ndarray):
    """Ablation lookahead: the unfiltered ISAC observation of the last slot."""
    return np.asarray(pos_hist)[:, -1, :].copy(), None


class ReplayBuffer:
    """Shared transition buffer D (Sec. III-D)."""

    def __init__(self, capacity: int, n_uav: int, state_dim: int,
                 n_actions: int, rng: np.random.Generator):
        self.capacity = capacity
        self.rng = rng
        self.states = np.zeros((capacity, n_uav, state_dim), dtype=np.float32)
        self.actions = np.zeros((capacity, n_uav), dtype=np.int64)
        self.rewards = np.zeros((capacity, n_uav), dtype=np.float32)
        self.next_states = np.zeros((capacity, n_uav, state_dim), dtype=np.float32)
        self.mask_next = np.ones((capacity, n_uav, n_actions), dtype=bool)
        self.done = np.zeros(capacity, dtype=np.float32)
        self.ptr = 0
        self.size = 0

    def add(self, states, actions, rewards, next_states, mask_next, done) -> None:
        i = self.ptr
        self.states[i] = states
        self.actions[i] = actions
        self.rewards[i] = rewards
        self.next_states[i] = next_states
        self.mask_next[i] = mask_next
        self.done[i] = float(done)
        self.ptr = (self.ptr + 1) % self.capacity
        self.size = min(self.size + 1, self.capacity)

    def __len__(self) -> int:
        return self.size

    def sample(self, batch: int) -> dict[str, np.ndarray]:
        idx = self.rng.integers(0, self.size, size=batch)
        return {
            "states": self.states[idx],
            "actions": self.actions[idx],
            "rewards": self.rewards[idx],
            "next_states": self.next_states[idx],
            "mask_next": self.mask_next[idx],
            "done": self.done[idx],
        }


def counterfactual_advantage(q_all: torch.Tensor, q_cf_baseline: torch.Tensor,
                             actions: torch.Tensor, tau_ent: float) -> torch.Tensor:
    """Eq. (27): A^CF = Q_u(a_u) - sum_{a'_u} pi_u(a'_u) Q_u(a'_u).

    ``q_all`` are the online Q values under the teammate-action context
    c_u(t, a_{-u}); ``q_cf_baseline`` are the (target-network) counterfactual
    values.  Returns [B,U].
    """
    q_taken = q_all.gather(-1, actions[..., None]).squeeze(-1)
    probs = (q_all.detach() / tau_ent).softmax(dim=-1)
    return q_taken - (probs * q_cf_baseline).sum(dim=-1)


@dataclass
class EpisodeStats:
    rate_gbps: float
    sla: list[float]
    ho_per_slot: float
    phi_sdn_mbps: float
    mean_latency_ms: float
    p99_latency_ms: float
    inner_ms: float
    loss_worker: float = float("nan")
    loss_ndt: float = float("nan")
    # Table 4 per-term breakdown, URLLC users only (ms)
    d_acc_ms: float = float("nan")
    d_sw_ms: float = float("nan")
    d_mig_ms: float = float("nan")
    d_bh_ms: float = float("nan")
    d_e2e_urllc_ms: float = float("nan")
    p_drop_pct: float = float("nan")
    rho_mean: float = float("nan")
    jain: float = float("nan")
    p_prop_w: float = float("nan")
    p_nonprop_w: float = float("nan")
    n_u2u: float = float("nan")
    ho_cost_mbps: float = float("nan")
    u2u_cost_mbps: float = float("nan")


class FeudalTrainer:
    def __init__(self, cfg: Config, seed: int = 0, device: str = "cpu",
                 warm_start: bool = True, stochastic: bool = True,
                 variant: Variant | None = None):
        self.variant = variant or PROPOSED
        self.cfg = cfg
        self.device = torch.device(device)
        self.rng = np.random.default_rng(seed)
        self.warm_start = warm_start
        self.stochastic = stochastic

        self.env = NetworkEnv(cfg, seed=seed)
        self.env.enable_u2u = self.variant.u2u
        self.dpso = DTHADPSO(self.env.system, cfg, seed=seed)

        self.worker = WorkerAgents(self.env.worker_state_dim, cfg,
                                   use_attention=self.variant.attention).to(self.device)
        self.worker_target = copy.deepcopy(self.worker).to(self.device)
        for p in self.worker_target.parameters():
            p.requires_grad_(False)
        self.manager = ManagerAgent(self.env.manager_state_dim, cfg).to(self.device)
        self.ndt = DigitalTwin(cfg).to(self.device)

        self.opt_worker = torch.optim.Adam(self.worker.parameters(), lr=cfg.marl.lr)
        self.opt_manager = torch.optim.Adam(self.manager.parameters(), lr=cfg.marl.lr)
        self.opt_ndt = torch.optim.Adam(self.ndt.parameters(), lr=cfg.dt.lr)

        self.buffer = ReplayBuffer(cfg.marl.buffer, self.env.n_uav,
                                   self.env.worker_state_dim, cfg.marl.n_actions,
                                   self.rng)
        if self.variant.ndt:
            self.env.ndt_predictor = lambda pos, snr: predict(
                self.ndt, pos, snr, cfg.dt.window)
        else:
            self.env.ndt_predictor = _raw_isac_lookahead
        self.history: dict[str, list] = {"episode": [], "rate_gbps": [],
                                         "sla_urllc": [], "ho_per_slot": [],
                                         "loss_worker": [], "loss_ndt": []}

    # ------------------------------------------------------------------
    def _t(self, x) -> torch.Tensor:
        return torch.as_tensor(np.asarray(x), dtype=torch.float32, device=self.device)

    def epsilon(self, episode: int) -> float:
        m = self.cfg.marl
        frac = episode / max(m.eps_decay_episodes, 1)
        return m.eps_end + (m.eps_start - m.eps_end) * math.exp(-frac)

    def select_actions(self, states: np.ndarray, mask: np.ndarray,
                       eps: float) -> np.ndarray:
        with torch.no_grad():
            q = self.worker(self._t(states)[None])[0]           # [U,A]
        q = q.masked_fill(~torch.as_tensor(mask, device=self.device), -1e9)
        if self.rng.random() < eps:
            return np.array([self.rng.choice(np.flatnonzero(mask[u]))
                             for u in range(mask.shape[0])])
        return q.argmax(dim=-1).cpu().numpy()

    # ------------------------------------------------------------------
    def _worker_update(self) -> float:
        m = self.cfg.marl
        batch = self.buffer.sample(m.batch)
        st = self._t(batch["states"])
        ac = torch.as_tensor(batch["actions"], device=self.device).long()
        rw = self._t(batch["rewards"])
        ns = self._t(batch["next_states"])
        nm = torch.as_tensor(batch["mask_next"], device=self.device)
        dn = self._t(batch["done"])

        cf = self.variant.counterfactual
        q_all, _ = self.worker.q_with_actions(st, ac, counterfactual=cf)
        q_taken = q_all.gather(-1, ac[..., None]).squeeze(-1)

        with torch.no_grad():
            # Eq. (27): Boltzmann baseline over the counterfactual critic.
            q_cf_target, _ = self.worker_target.q_with_actions(
                st, ac, counterfactual=cf)
            a_cf = counterfactual_advantage(q_all, q_cf_target, ac, m.tau_ent)
            if not cf:
                a_cf = torch.zeros_like(a_cf)

            # Double-DQN bootstrap with masked greedy next action.
            q_next_online = self.worker(ns).masked_fill(~nm, -1e9)
            a_next = q_next_online.argmax(dim=-1, keepdim=True)
            q_next = self.worker_target(ns).gather(-1, a_next).squeeze(-1)
            target = rw + m.kappa_cf * a_cf + m.gamma * (1.0 - dn[:, None]) * q_next

        loss = F.smooth_l1_loss(q_taken, target.detach())
        self.opt_worker.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(self.worker.parameters(), m.grad_clip)
        self.opt_worker.step()
        return float(loss.detach())

    def _manager_update(self, state: torch.Tensor, logprob: torch.Tensor,
                        value: torch.Tensor, reward: float,
                        next_state: torch.Tensor) -> float:
        m = self.cfg.marl
        with torch.no_grad():
            v_next = self.manager.value_head(next_state).squeeze(-1)
        advantage = reward + (m.gamma ** self.cfg.physical.macro_interval) * v_next \
            - value.detach()
        loss = -(advantage.detach() * logprob).mean() \
            + 0.5 * F.mse_loss(value, torch.full_like(value, reward))
        self.opt_manager.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(self.manager.parameters(), m.grad_clip)
        self.opt_manager.step()
        return float(loss.detach())

    def _ndt_update(self) -> float | None:
        sample = self.env.ndt_sample()
        if sample is None:
            return None
        seqs, target = sample                       # [K,3,Hw,5], [K,3]
        k, n_steps, hw, _ = seqs.shape
        x = torch.as_tensor(seqs.reshape(k * n_steps, hw, 5), device=self.device)
        pred, _ = self.ndt(x)
        pred = pred.view(k, n_steps, 3)
        loss, _, _ = kinematic_mse(pred, self._t(target), self.cfg.dt.lambda_kin)
        self.opt_ndt.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(self.ndt.parameters(), self.cfg.marl.grad_clip)
        self.opt_ndt.step()
        return float(loss.detach())

    # ------------------------------------------------------------------
    def run_episode(self, seed: int | None = None, learn: bool = True,
                    episode: int = 0) -> EpisodeStats:
        cfg, m = self.cfg, self.cfg.marl
        self.env.reset(seed=seed)
        eps = self.epsilon(episode) if learn else 0.0
        u, s = self.env.n_uav, N_SLICES
        goals = np.zeros((u, 3), dtype=np.float32)
        beta = np.full((u, s), 1.0 / s)

        macro_state = None
        macro_logp = None
        macro_value = None
        macro_reward = 0.0

        rates: list[float] = []
        sla: list[list[float]] = []
        ho: list[float] = []
        phi: list[float] = []
        lat: list[float] = []
        inner: list[float] = []
        loss_w: list[float] = []
        loss_dt: list[float] = []
        bd: dict[str, list] = {"acc": [], "sw": [], "mig": [], "bh": [],
                              "e2e": []}
        p_drop_all: list[np.ndarray] = []
        rho_all: list[np.ndarray] = []
        jain_all: list[float] = []
        p_prop_all: list[float] = []
        n_u2u_all: list[float] = []

        if self.variant.n_iter is not None:
            n_iter = self.variant.n_iter
        elif self.warm_start:
            n_iter = cfg.dpso.n_iter
        else:
            n_iter = cfg.dpso.n_iter_cold
        static_beta = np.tile(np.asarray(STATIC_SLICES, dtype=float), (u, 1))

        for t in range(cfg.physical.slots):
            if not self.variant.manager:                        # static FDMA
                beta = static_beta
                goals = np.zeros((u, 3), dtype=np.float32)
            elif t % cfg.physical.macro_interval == 0:          # Algorithm 2, 6-8
                ms = self._t(self.env.manager_state())[None]
                # Keep the graph: logp/value feed the macro policy-gradient step.
                b_t, g_t, logp, val = self.manager(ms, sample=learn)
                beta = b_t[0].detach().cpu().numpy()
                goals = (g_t[0].detach().cpu().numpy() if self.variant.goals
                         else np.zeros((u, 3), dtype=np.float32))
                macro_state, macro_logp, macro_value = ms, logp, val
                macro_reward = 0.0

            states = self.env.worker_states(goals)               # line 10
            mask = self.env.safety_mask()
            actions = self.select_actions(states, mask, eps)     # line 11

            ctx = self.env.step(actions, beta)
            out = self.dpso.solve(ctx, warm_start=self.warm_start,
                                  n_iter=n_iter)                 # line 13
            step = self.env.realize(out.eta)                     # line 11-13
            res = step.res

            # Eq. (26): composite feudal step reward
            r_team = res.fitness_mbps / 1e3
            g = goals / np.maximum(np.linalg.norm(goals, axis=1, keepdims=True), 1e-6)
            d = step.displacement
            cos = (d * g).sum(axis=1) / np.maximum(np.linalg.norm(d, axis=1), 1e-6)
            r_int = np.clip(cos, -1.0, 1.0)
            rewards = (1.0 - m.lambda_feud) * r_team \
                - m.zeta_e * step.p_prop_w + m.lambda_feud * r_int

            if learn:
                next_states = self.env.worker_states(goals)
                next_mask = self.env.safety_mask()
                self.buffer.add(states, actions, rewards.astype(np.float32),
                                next_states, next_mask,
                                done=(t == cfg.physical.slots - 1))
                if len(self.buffer) >= m.b_min:
                    loss_w.append(self._worker_update())
                l = self._ndt_update()
                if l is not None:
                    loss_dt.append(l)

            macro_reward += r_team
            rates.append(res.total_rate_bps)
            sla.append([res.sla_fraction(self.env.slice_of, k) for k in range(s)])
            ho.append(res.n_ho)
            phi.append(res.phi_sdn_bps / 1e6)
            lat.append(res.mean_latency_ms())
            inner.append(out.elapsed_s * 1e3)

            # Table 4: per-term latency of the URLLC users of this slot.
            m_urllc = self.env.slice_of == 1
            act = res.rate_bps > 0.0
            sw_k = np.where(act, res.d_sw_s[None, :], 0.0).max(axis=1)
            bh_k = np.where(act, res.d_bh_s[None, :], 0.0).max(axis=1)
            bd["acc"].append(res.d_acc_s[m_urllc])
            bd["sw"].append(sw_k[m_urllc])
            bd["mig"].append(res.d_mig_s[m_urllc])
            bd["bh"].append(bh_k[m_urllc])
            bd["e2e"].append(res.d_e2e_s[m_urllc])
            p_drop_all.append(res.p_drop)
            rho_all.append(res.rho)
            jain_all.append(jain_index(res.rate_acc_bps))
            p_prop_all.append(float(step.p_prop_w.sum()))
            n_u2u_all.append(float(res.n_u2u))

            if learn and self.variant.manager and \
                    (t + 1) % cfg.physical.macro_interval == 0:
                self._manager_update(macro_state, macro_logp, macro_value,
                                     macro_reward,
                                     self._t(self.env.manager_state())[None])
            if learn and (t + 1) % m.sync_every == 0:            # line 19-21
                self._sync_targets()

        def _avg(xs: list) -> float:
            if not xs:
                return float("nan")
            a = np.concatenate([np.atleast_1d(x) for x in xs])
            a = a[np.isfinite(a)]
            return float(np.mean(a)) if a.size else float("nan")

        ho_mean = float(np.mean(ho))
        u2u_mean = _avg(n_u2u_all)
        sdn = self.cfg.sdn
        return EpisodeStats(
            rate_gbps=float(np.mean(rates) / 1e9),
            sla=[float(np.mean([x[k] for x in sla])) for k in range(s)],
            ho_per_slot=ho_mean,
            phi_sdn_mbps=float(np.mean(phi)),
            mean_latency_ms=float(np.nanmean(lat)),
            p99_latency_ms=float(np.nanpercentile(lat, 99)) if lat else float("nan"),
            inner_ms=float(np.mean(inner)),
            loss_worker=float(np.mean(loss_w)) if loss_w else float("nan"),
            loss_ndt=float(np.mean(loss_dt)) if loss_dt else float("nan"),
            d_acc_ms=1e3 * _avg(bd["acc"]),
            d_sw_ms=1e3 * _avg(bd["sw"]),
            d_mig_ms=1e3 * _avg(bd["mig"]),
            d_bh_ms=1e3 * _avg(bd["bh"]),
            d_e2e_urllc_ms=1e3 * _avg(bd["e2e"]),
            p_drop_pct=100.0 * _avg(p_drop_all),
            rho_mean=_avg(rho_all),
            jain=_avg(jain_all),
            p_prop_w=_avg(p_prop_all),
            p_nonprop_w=non_propulsion_power(self.cfg),
            n_u2u=u2u_mean,
            ho_cost_mbps=sdn.xi_mig_bps * ho_mean / 1e6,
            u2u_cost_mbps=sdn.xi_u2u_bps * u2u_mean / 1e6,
        )

    def _sync_targets(self) -> None:
        self.worker_target.load_state_dict(self.worker.state_dict())

    # ------------------------------------------------------------------
    def train(self, episodes: int | None = None, log: Callable[[str], None] | None = None
              ) -> dict[str, list]:
        cfg = self.cfg
        episodes = cfg.marl.episodes if episodes is None else episodes
        log = log or (lambda msg: None)
        for ep in range(episodes):
            stats = self.run_episode(seed=int(self.rng.integers(1 << 30)),
                                     learn=True, episode=ep)
            self.history["episode"].append(ep + 1)
            self.history["rate_gbps"].append(stats.rate_gbps)
            self.history["sla_urllc"].append(stats.sla[1])
            self.history["ho_per_slot"].append(stats.ho_per_slot)
            self.history["loss_worker"].append(stats.loss_worker)
            self.history["loss_ndt"].append(stats.loss_ndt)
            log(f"ep {ep + 1:4d} | rate {stats.rate_gbps:.3f} Gbps | "
                f"URLLC SLA {stats.sla[1] * 100:.2f}% | HO {stats.ho_per_slot:.2f}/slot | "
                f"phi {stats.phi_sdn_mbps:.2f} Mbps | DPSO {stats.inner_ms:.1f} ms")
        return self.history

    # ------------------------------------------------------------------
    def save(self, path: str) -> None:
        torch.save({
            "worker": self.worker.state_dict(),
            "manager": self.manager.state_dict(),
            "ndt": self.ndt.state_dict(),
            "config": self.cfg,
        }, path)

    def load(self, path: str) -> None:
        ckpt = torch.load(path, map_location=self.device, weights_only=False)
        self.worker.load_state_dict(ckpt["worker"])
        self.worker_target.load_state_dict(ckpt["worker"])
        self.manager.load_state_dict(ckpt["manager"])
        self.ndt.load_state_dict(ckpt["ndt"])
