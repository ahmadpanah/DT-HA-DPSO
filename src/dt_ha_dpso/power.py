"""Rotary-wing propulsion power (Eq. 2) and energy efficiency (Eq. 19)."""

from __future__ import annotations

import numpy as np

from .config import Config

# Rotary-wing constants of Eq. (2), Sec. II-A.
P0_W = 79.86
P_IND_W = 88.63
U_TIP = 120.0          # m/s
V0 = 4.03              # m/s
PARASITE_COEFF = 0.06225   # [kg/m] = d0 * rho * s_rot * A_rot (Table 2)


def propulsion_power(v: np.ndarray | float) -> np.ndarray:
    """P_prop(V) for V = ||v|| [m/s], Eq. (2).  Returns watts.

    P_prop = P0 (1 + 3V^2/U_tip^2) + c_par V^3
             + P_ind (sqrt(1 + V^4/(4 v0^4)) - V^2/(2 v0^2))^(1/2)

    Numeric anchors from the paper: P_prop(0) = 168.49 W,
    P_prop(15) = 212.40 W (83.603 + 105.046 + 23.751).
    """
    v = np.abs(np.asarray(v, dtype=float))
    profile = P0_W * (1.0 + 3.0 * v ** 2 / U_TIP ** 2)
    parasite = 0.5 * PARASITE_COEFF * v ** 3
    induced = P_IND_W * np.sqrt(
        np.sqrt(1.0 + v ** 4 / (4.0 * V0 ** 4)) - v ** 2 / (2.0 * V0 ** 2)
    )
    return profile + parasite + induced


def hover_power() -> float:
    return float(propulsion_power(0.0))


def non_propulsion_power(cfg: Config) -> float:
    """RF/ISAC + P4 compute + HAP controller + UE uplink (Eq. 19)."""
    p = cfg.physical
    return (p.n_uav * (p.p_rf_isac_w + p.p_comp_w)
            + p.p_ctrl_hap_w
            + p.n_ue * p.p_ue_w)


def energy_efficiency(total_bits: float, total_energy_j: float) -> float:
    """Bits per joule (reported in Mbits/J by dividing by 1e6)."""
    return float(total_bits) / max(float(total_energy_j), 1e-12)
