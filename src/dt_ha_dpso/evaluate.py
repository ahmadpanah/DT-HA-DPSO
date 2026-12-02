"""Evaluation over unseen test episodes (Sec. IV-A).

Reports the per-slot metrics of Tables 3-4: carried sum-rate, propulsion and
total energy efficiency, per-slice SLA satisfaction, mean / P99 E2E latency,
handover rate, SDN overhead, Jain fairness and inner-loop runtime.
"""

from __future__ import annotations

import numpy as np
import torch

from .config import Config, N_SLICES
from .digital_twin import predict
from .dpso import DTHADPSO
from .env import NetworkEnv
from .power import non_propulsion_power
from .system import jain_index


@torch.no_grad()
def evaluate(cfg: Config, trainer, episodes: int = 3, seed: int = 10_000,
             warm_start: bool = True) -> dict[str, float]:
    """Run greedy (epsilon = 0) rollouts and aggregate the reported metrics."""
    env = NetworkEnv(cfg, seed=seed)
    env.ndt_predictor = lambda pos, snr: predict(trainer.ndt, pos, snr, cfg.dt.window)
    dpso = DTHADPSO(env.system, cfg, seed=seed)

    bits_total = 0.0
    prop_energy = 0.0
    nonprop_energy = 0.0
    per_user_rate = np.zeros(env.n_ue)
    sla_slice = np.zeros(N_SLICES)
    slice_slots = np.zeros(N_SLICES)
    user_slots = 0
    ho: list[float] = []
    phi: list[float] = []
    delay: list[np.ndarray] = []
    p_drop: list[np.ndarray] = []
    rates: list[float] = []
    inner_ms: list[float] = []
    rho: list[np.ndarray] = []

    for ep in range(episodes):
        env.reset(seed=seed + ep)
        u, s = env.n_uav, N_SLICES
        goals = np.zeros((u, 3), dtype=np.float32)
        beta = np.full((u, s), 1.0 / s)
        p_nonprop = non_propulsion_power(cfg)

        for t in range(cfg.physical.slots):
            if t % cfg.physical.macro_interval == 0:
                ms = torch.as_tensor(env.manager_state(), dtype=torch.float32)[None]
                b_t, g_t, _, _ = trainer.manager(ms, sample=False)
                beta = b_t[0].numpy()
                goals = g_t[0].numpy()

            states = torch.as_tensor(env.worker_states(goals), dtype=torch.float32)[None]
            q = trainer.worker(states)[0].masked_fill(
                ~torch.as_tensor(env.safety_mask()), -1e9)
            actions = q.argmax(dim=-1).numpy()

            ctx = env.step(actions, beta)
            out = dpso.solve(ctx, warm_start=warm_start)
            step = env.realize(out.eta)
            res = step.res

            bits_total += res.total_rate_bps * cfg.physical.slot_s
            prop_energy += float(step.p_prop_w.sum()) * cfg.physical.slot_s
            nonprop_energy += p_nonprop * cfg.physical.slot_s
            per_user_rate += res.rate_acc_bps
            for k in range(s):
                m = env.slice_of == k
                sla_slice[k] += np.sum(res.psi_sla[m])
                slice_slots[k] += np.count_nonzero(m)
            user_slots += env.n_ue
            ho.append(res.n_ho)
            phi.append(res.phi_sdn_bps / 1e6)
            delay.append(res.d_e2e_s * 1e3)
            p_drop.append(res.p_drop)
            rho.append(res.rho)
            rates.append(res.total_rate_bps / 1e9)
            inner_ms.append(out.elapsed_s * 1e3)

    d = np.concatenate(delay)
    d = d[np.isfinite(d)]
    return {
        "rate_gbps": float(np.mean(rates)),
        "ee_prop_mbit_per_j": bits_total / max(prop_energy, 1e-9) / 1e6,
        "ee_tot_mbit_per_j": bits_total / max(prop_energy + nonprop_energy, 1e-9) / 1e6,
        "sla_eMBB": float(sla_slice[0] / max(slice_slots[0], 1)),
        "sla_URLLC": float(sla_slice[1] / max(slice_slots[1], 1)),
        "sla_mMTC": float(sla_slice[2] / max(slice_slots[2], 1)),
        "sla_mean": float(sla_slice.mean() / max(slice_slots.mean(), 1)),
        "delay_mean_ms": float(d.mean()) if d.size else float("inf"),
        "delay_p99_ms": float(np.percentile(d, 99)) if d.size else float("inf"),
        "ho_per_slot": float(np.mean(ho)),
        "phi_sdn_mbps": float(np.mean(phi)),
        "p_drop_pct": float(np.mean(np.concatenate(p_drop)) * 100.0),
        "rho_mean": float(np.mean(np.concatenate(rho))),
        "jain": jain_index(per_user_rate),
        "inner_ms": float(np.mean(inner_ms)),
        "episodes": float(episodes),
    }
