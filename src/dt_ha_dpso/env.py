"""HAP-UAV-Ground environment (Sec. II, Algorithm 2 lines 3-15).

The environment owns physical state only.  Learning and the inner-loop solver
live in :mod:`marl.trainer` and :mod:`dpso`; the environment exposes

  * ``worker_states(goals)`` -> local observations s_u(t)          (Eq. 24)
  * ``manager_state()``      -> global state s_HAP(tm)             (Sec. III-C)
  * ``safety_mask()``        -> admissible maneuvers                (Eq. 18i)
  * ``step(actions, beta)``  -> lookahead :class:`SlotContext` for tau = t+1
  * ``realize(eta)``         -> realised :class:`SlotResult` for slot t+1
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .channel import channel_gain, distances, evolve_shadowing, u2u_capacity
from .config import Config, N_SLICES
from .digital_twin import build_sequence, constant_velocity_extrapolation
from .isac import sense
from .power import propulsion_power
from .system import SlotContext, SlotResult, SystemModel

# action id -> unit displacement (0 hover, 1 up, 2 down, 3 left, 4 right,
# 5 forward (+x), 6 backward (-x))
ACTION_DIRS = np.array([
    [0.0, 0.0, 0.0],
    [0.0, 0.0, 1.0],
    [0.0, 0.0, -1.0],
    [0.0, -1.0, 0.0],
    [0.0, 1.0, 0.0],
    [1.0, 0.0, 0.0],
    [-1.0, 0.0, 0.0],
])


@dataclass
class StepResult:
    """Realised outcome of one slot."""

    res: SlotResult
    eta: np.ndarray
    uav_pos: np.ndarray
    speed: np.ndarray
    displacement: np.ndarray
    p_prop_w: np.ndarray
    t: int


class NetworkEnv:
    def __init__(self, cfg: Config, seed: int = 0):
        self.cfg = cfg
        self.rng = np.random.default_rng(seed)
        self.system = SystemModel(cfg)
        self.n_uav = cfg.physical.n_uav
        self.n_ue = cfg.physical.n_ue
        self.ndt_window = cfg.dt.window
        self.ndt_predictor = None
        # Ablation switch: with U2U routing disabled the mesh has no capacity,
        # so _route() finds no neighbour and no overflow tunnel is created.
        self.enable_u2u = True
        self.reset()

    # ------------------------------------------------------------------
    # State construction
    # ------------------------------------------------------------------
    def _make_slices(self) -> np.ndarray:
        fracs = self.cfg.physical.slice_fractions
        counts = [int(round(f * self.n_ue)) for f in fracs]
        counts[-1] = self.n_ue - sum(counts[:-1])
        sl = np.concatenate([np.full(c, s, dtype=np.int64) for s, c in enumerate(counts)])
        return self.rng.permutation(sl)

    def _initial_uav_positions(self) -> np.ndarray:
        p = self.cfg.physical
        angles = np.linspace(0.0, 2.0 * np.pi, self.n_uav, endpoint=False)
        radius = 0.25 * p.area_m
        pos = np.zeros((self.n_uav, 3))
        pos[:, 0] = p.area_m / 2 + radius * np.cos(angles)
        pos[:, 1] = p.area_m / 2 + radius * np.sin(angles)
        pos[:, 2] = np.clip(100.0, p.h_min_m, p.h_max_m)
        return pos

    def reset(self, seed: int | None = None) -> None:
        if seed is not None:
            self.rng = np.random.default_rng(seed)
        p = self.cfg.physical
        self.t = 0
        self.slice_of = self._make_slices()
        self.demand_bps = self.system.A_slice[self.slice_of]
        self.ue_pos = np.zeros((self.n_ue, 3))
        self.ue_pos[:, 0] = self.rng.uniform(0.0, p.area_m, self.n_ue)
        self.ue_pos[:, 1] = self.rng.uniform(0.0, p.area_m, self.n_ue)
        self.ue_pos[:, 2] = p.h_ue_m
        self.ue_vel = np.zeros((self.n_ue, 2))
        self.uav_pos = self._initial_uav_positions()
        self.eta_prev: np.ndarray | None = None
        self._pending: dict | None = None

        # AR(1) shadowing state, shape [K,U] per propagation regime
        self.chi = (self.rng.normal(0.0, p.chi_los_db, (self.n_ue, self.n_uav)),
                    self.rng.normal(0.0, p.chi_nlos_db, (self.n_ue, self.n_uav)))
        self.h2, self.p_los = channel_gain(self.ue_pos, self.uav_pos,
                                           p, chi=self.chi)
        z_hat, snr, sigma, serving = sense(self.ue_pos, self.uav_pos, self.rng,
                                           self.cfg.isac, p)
        self.pos_hist = z_hat[:, None, :].copy()          # [K,1,3]
        self.snr_hist = snr[:, None].copy()               # [K,1]
        self.obs_sigma = sigma
        self.serving_uav = serving
        self._update_obs_stats(z_hat, snr)

    def _update_obs_stats(self, z_hat: np.ndarray, snr: np.ndarray) -> None:
        self.last_obs = z_hat
        self.last_snr = snr

    # ------------------------------------------------------------------
    # Observations for the agents
    # ------------------------------------------------------------------
    @property
    def worker_state_dim(self) -> int:
        return 3 + 2 + N_SLICES + 1 + 3 + 1

    def _nearest_assignment(self, ue_pos: np.ndarray,
                            uav_pos: np.ndarray) -> np.ndarray:
        d2d, _ = distances(ue_pos, uav_pos)
        return np.argmin(d2d, axis=1)

    def _loads_and_density(self, ue_pos: np.ndarray,
                           uav_pos: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        nearest = self._nearest_assignment(ue_pos, uav_pos)
        density = np.bincount(nearest, minlength=self.n_uav) / max(self.n_ue, 1)
        loads = np.zeros((self.n_uav, N_SLICES))
        c_bh = self.cfg.physical.c_bh_bps
        for s in range(N_SLICES):
            m = self.slice_of == s
            demand = float(self.demand_bps[m].sum())
            for u in range(self.n_uav):
                share = np.count_nonzero(nearest[m] == u) / max(np.count_nonzero(m), 1)
                loads[u, s] = min(1.0, share * demand / c_bh)
        return loads, density

    def worker_states(self, goals: np.ndarray) -> np.ndarray:
        """s_u(t) of Eq. (24), shape [U, 10 + |S|]."""
        delta = self.uav_pos[:, None, :] - self.uav_pos[None, :, :]
        d = np.linalg.norm(delta, axis=-1)
        if self.n_uav > 1:
            d_min = np.where(np.eye(self.n_uav, dtype=bool),
                             np.inf, d).min(axis=1)
            d_avg = (d.sum(axis=1) - np.diag(d)) / (self.n_uav - 1)
        else:
            d_min = np.zeros(1)
            d_avg = np.zeros(1)

        loads, density = self._loads_and_density(self.ue_pos, self.uav_pos)
        out = np.zeros((self.n_uav, self.worker_state_dim), dtype=np.float32)
        out[:, 0:3] = self.uav_pos
        out[:, 3] = d_avg / self.cfg.physical.area_m
        out[:, 4] = d_min / self.cfg.physical.area_m
        out[:, 5:5 + N_SLICES] = loads
        out[:, 5 + N_SLICES] = density
        out[:, 6 + N_SLICES:9 + N_SLICES] = np.asarray(goals, dtype=np.float32)
        out[:, -1] = self.t / max(self.cfg.physical.slots, 1)
        return out

    def manager_state(self) -> np.ndarray:
        """s_HAP(tm) = [positions, per-slice loads, NDT user density]."""
        loads, density = self._loads_and_density(self.ue_pos, self.uav_pos)
        return np.concatenate([self.uav_pos.ravel(), loads.ravel(), density]).astype(np.float32)

    @property
    def manager_state_dim(self) -> int:
        return 3 * self.n_uav + self.n_uav * N_SLICES + self.n_uav

    # ------------------------------------------------------------------
    # Safety mask (Eq. 18i) and action application
    # ------------------------------------------------------------------
    def _valid_position(self, pos: np.ndarray, other: np.ndarray) -> bool:
        p = self.cfg.physical
        if not (0.0 <= pos[0] <= p.area_m and 0.0 <= pos[1] <= p.area_m):
            return False
        if not (p.h_min_m - 1e-9 <= pos[2] <= p.h_max_m + 1e-9):
            return False
        if other.size:
            if np.min(np.linalg.norm(other - pos, axis=1)) < p.d_min_m - 1e-9:
                return False
        return True

    def safety_mask(self) -> np.ndarray:
        p = self.cfg.physical
        step = p.v_max * p.slot_s
        mask = np.ones((self.n_uav, len(ACTION_DIRS)), dtype=bool)
        for u in range(self.n_uav):
            others = np.delete(self.uav_pos, u, axis=0)
            for a in range(len(ACTION_DIRS)):
                cand = self.uav_pos[u] + ACTION_DIRS[a] * step
                mask[u, a] = self._valid_position(cand, others)
        mask[:, 0] = True
        return mask

    def _apply_actions(self, actions: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        p = self.cfg.physical
        step = p.v_max * p.slot_s
        new_pos = self.uav_pos.copy()
        for u in range(self.n_uav):
            a = int(actions[u])
            cand = self.uav_pos[u] + ACTION_DIRS[a] * step
            others = np.delete(new_pos, u, axis=0)
            if self._valid_position(cand, others):
                new_pos[u] = cand
        return new_pos, new_pos - self.uav_pos

    # ------------------------------------------------------------------
    # Slot transition
    # ------------------------------------------------------------------
    def lookahead_ue_positions(self) -> np.ndarray:
        p = self.cfg.physical
        if self.ndt_predictor is not None:
            try:
                z_pred, _ = self.ndt_predictor(self.pos_hist, self.snr_hist)
            except Exception:                      # pragma: no cover - safety net
                z_pred = constant_velocity_extrapolation(self.pos_hist)
        else:
            z_pred = constant_velocity_extrapolation(self.pos_hist)
        z_pred = np.asarray(z_pred, dtype=float).copy()
        z_pred[:, 0] = np.clip(z_pred[:, 0], 0.0, p.area_m)
        z_pred[:, 1] = np.clip(z_pred[:, 1], 0.0, p.area_m)
        z_pred[:, 2] = p.h_ue_m
        return z_pred

    def step(self, actions: np.ndarray, beta: np.ndarray) -> SlotContext:
        """Advance the physical UAV state and build the tau = t+1 context."""
        new_pos, disp = self._apply_actions(actions)
        speed = np.linalg.norm(disp, axis=1) / self.cfg.physical.slot_s

        z_pred = self.lookahead_ue_positions()
        # DT lookahead h_bar^2: predicted positions plus the *persisted* shadowing
        # state (AR(1) makes it the best available one-slot predictor).
        h2_pred, _ = channel_gain(z_pred, new_pos, self.cfg.physical,
                                  chi=self.chi)
        cap = (u2u_capacity(new_pos, self.cfg.physical)
               if self.enable_u2u else np.zeros((self.n_uav, self.n_uav)))

        ctx = SlotContext(
            slice_of=self.slice_of,
            h2=h2_pred,
            demand_bps=self.demand_bps,
            beta=beta,
            prev_eta=self.eta_prev,
            u2u_cap=cap,
            uav_pos=new_pos,
        )
        self._pending = dict(pos=new_pos, disp=disp, speed=speed, beta=beta,
                             ctx=ctx, u2u=cap, z_pred=z_pred)
        return ctx

    def _move_ues(self) -> None:
        p = self.cfg.physical
        if p.v_ue_max <= 0.0:
            return
        sigma = 0.5
        a = p.gm_alpha
        noise = self.rng.normal(0.0, sigma, size=self.ue_vel.shape)
        self.ue_vel = a * self.ue_vel + np.sqrt(1.0 - a ** 2) * noise
        speed = np.linalg.norm(self.ue_vel, axis=1, keepdims=True)
        self.ue_vel *= np.minimum(1.0, p.v_ue_max / np.maximum(speed, 1e-9))
        self.ue_pos[:, :2] += self.ue_vel * p.slot_s
        for axis in (0, 1):
            low = self.ue_pos[:, axis] < 0.0
            high = self.ue_pos[:, axis] > p.area_m
            self.ue_pos[low, axis] = -self.ue_pos[low, axis]
            self.ue_pos[high, axis] = 2.0 * p.area_m - self.ue_pos[high, axis]
            self.ue_vel[low, axis] *= -1.0
            self.ue_vel[high, axis] *= -1.0

    def realize(self, eta: np.ndarray) -> StepResult:
        """Commit slot t+1 with realised channels and evaluate ``eta``."""
        assert self._pending is not None, "call step() before realize()"
        pend = self._pending
        self.t += 1
        self.uav_pos = pend["pos"]
        self._move_ues()
        self.chi = evolve_shadowing(self.chi, self.cfg.physical, self.rng)

        self.h2, self.p_los = channel_gain(self.ue_pos, self.uav_pos,
                                           self.cfg.physical, chi=self.chi)
        z_hat, snr, sigma, serving = sense(self.ue_pos, self.uav_pos, self.rng,
                                           self.cfg.isac, self.cfg.physical)
        self.pos_hist = np.concatenate([self.pos_hist, z_hat[:, None, :]], axis=1)
        self.snr_hist = np.concatenate([self.snr_hist, snr[:, None]], axis=1)
        keep = self.ndt_window + 5
        if self.pos_hist.shape[1] > keep:
            self.pos_hist = self.pos_hist[:, -keep:]
            self.snr_hist = self.snr_hist[:, -keep:]
        self.obs_sigma = sigma
        self.serving_uav = serving
        self._update_obs_stats(z_hat, snr)

        ctx = SlotContext(
            slice_of=self.slice_of, h2=self.h2, demand_bps=self.demand_bps,
            beta=pend["beta"], prev_eta=self.eta_prev,
            u2u_cap=pend["u2u"], uav_pos=self.uav_pos,
        )
        res = self.system.evaluate(eta, ctx)
        self.eta_prev = np.asarray(eta, dtype=float).copy()
        self._pending = None

        return StepResult(res=res, eta=self.eta_prev.copy(), uav_pos=self.uav_pos.copy(),
                          speed=pend["speed"], displacement=pend["disp"],
                          p_prop_w=propulsion_power(pend["speed"]), t=self.t)

    # ------------------------------------------------------------------
    # NDT supervision sample (Sec. II-B / Eq. 6)
    # ------------------------------------------------------------------
    def ndt_sample(self) -> tuple[np.ndarray, np.ndarray] | None:
        """(sequences [K,3,Hw,5] for t-2,t-1,t , target [K,3] at t)."""
        if self.pos_hist.shape[1] < 3:
            return None
        seqs = []
        for shift in (2, 1, 0):
            end = self.pos_hist.shape[1] - shift
            seqs.append(build_sequence(self.pos_hist[:, :end],
                                       self.snr_hist[:, :end],
                                       self.ndt_window))
        return np.stack(seqs, axis=1), self.pos_hist[:, -1, :].copy()
