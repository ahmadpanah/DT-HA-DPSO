"""P4 finite-buffer queueing and latency model (Eq. 15-17)."""

from __future__ import annotations

import numpy as np

from .config import SDNConfig


def mm1n(lam: np.ndarray, mu: float, n_buf: int) -> tuple[np.ndarray, np.ndarray]:
    """M/M/1/N queue: (blocking probability, mean queue length in packets).

    Eq. (16), evaluated for every rho > 0 including the rho = 1 singularity
    (P_drop = 1/(N+1), L_bar = N/2).  Note rho > 1 lies outside the stationary
    regime; the scheduler clamps switch utilisation to rho_max = 0.92 (18g), so
    callers never rely on the overloaded branch.
    """
    lam = np.asarray(lam, dtype=float)
    rho = lam / mu
    n = float(n_buf)

    near_one = np.abs(rho - 1.0) < 1e-9
    rho_safe = np.where(near_one, 1.0 + 1e-9, rho)

    rho_pow = rho_safe ** n_buf
    rho_pow1 = rho_safe ** (n_buf + 1)

    p_drop_general = (1.0 - rho_safe) * rho_pow / (1.0 - rho_pow1)
    lbar_general = rho_safe / (1.0 - rho_safe) - (n + 1.0) * rho_pow1 / (1.0 - rho_pow1)

    p_drop = np.where(near_one, 1.0 / (n + 1.0), np.clip(p_drop_general, 0.0, 1.0))
    lbar = np.where(near_one, n / 2.0, np.maximum(lbar_general, 0.0))

    # rho -> 0 limits
    p_drop = np.where(rho <= 0.0, 0.0, p_drop)
    lbar = np.where(rho <= 0.0, 0.0, lbar)
    return p_drop, lbar


def switch_delay(lam: np.ndarray, cfg: SDNConfig
                 ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """P4 switch delay D_sw = tau_P4 + L_bar / (lam (1 - P_drop)), Eq. (16)."""
    p_drop, lbar = mm1n(lam, cfg.mu_p4_pkts, cfg.n_buf)
    lam_safe = np.maximum(np.asarray(lam, dtype=float), 1e-12)
    service = lam_safe * (1.0 - p_drop)
    d_sw = cfg.tau_p4_s + np.where(service > 1e-12, lbar / np.maximum(service, 1e-12), 0.0)
    # A switch with (almost) no traffic only pays the pipeline traversal.
    d_sw = np.where(np.asarray(lam) <= 1e-9, cfg.tau_p4_s, d_sw)
    return d_sw, p_drop, lbar


def backhaul_delay(r_bh: np.ndarray, packet_bits: np.ndarray, cfg: SDNConfig,
                   c_bh_bps: float) -> np.ndarray:
    """M/D/1 backhaul queueing + serialisation delay, Eq. (17).

    D_BH = L/C_BH + rho_BH * L_bar / (2 C_BH (1 - min(rho_BH_max, rho_BH)))
    """
    rho = np.clip(np.asarray(r_bh, dtype=float) / c_bh_bps, 0.0, cfg.rho_bh_max)
    serialisation = np.asarray(packet_bits, dtype=float) / c_bh_bps
    denom = 2.0 * c_bh_bps * np.maximum(1.0 - rho, 1e-6)
    queue = rho * cfg.mean_pkt_bits / denom
    return serialisation + queue


def e2e_latency(d_acc: np.ndarray, d_mig: np.ndarray, d_sw: np.ndarray,
                d_bh: np.ndarray, tau_trans_s: float,
                active: np.ndarray) -> np.ndarray:
    """End-to-end latency, Eq. (17).

    Every term is [K] except the UAV-indexed ones [U]; the max is taken over
    the UAVs currently serving user k (|eta_k|_0 <= L_max).
    """
    d_acc = np.asarray(d_acc, dtype=float)
    d_mig = np.asarray(d_mig, dtype=float)
    per_uav = np.asarray(d_sw, dtype=float) + np.asarray(d_bh, dtype=float) + tau_trans_s

    masked = np.where(active, per_uav[None, :], 0.0)          # [K,U]
    best = np.max(masked, axis=1)
    has_link = np.any(active, axis=1)
    return d_acc + d_mig + np.where(has_link, best, np.inf)
