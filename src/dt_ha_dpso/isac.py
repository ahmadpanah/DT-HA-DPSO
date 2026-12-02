"""6G ISAC echo sensing and CRLB position observation (Eq. 3-4).

Each UE is sensed by its strongest UAV (argmax echo SNR); the returned noisy
position has diagonal covariance diag(sigma_x^2, sigma_y^2, 0), i.e. the
altitude is known (the paper's ground-UE assumption).
"""

from __future__ import annotations

import numpy as np

from .config import ISACConfig, PhysicalConfig
from .channel import db_to_linear, distances


def echo_snr(d_3d: np.ndarray, cfg: ISACConfig) -> np.ndarray:
    """Two-way radar echo SNR, Eq. (3)."""
    g = db_to_linear(cfg.g_isac_dbi)
    num = cfg.p_isac_w * g ** 2 * cfg.lambda_c_m ** 2 * cfg.sigma_rcs_m2
    den = ((4.0 * np.pi) ** 3) * np.clip(d_3d, 1e-3, None) ** 4 \
        * db_to_linear(cfg.l_clutter_db) * physical_n0() * cfg.b_rms_hz
    return num / np.maximum(den, 1e-300)


def physical_n0() -> float:
    """Thermal noise PSD -174 dBm/Hz in W/Hz (avoids a config cycle)."""
    return 3.9810717055349722e-21


def crlb_sigma(snr: np.ndarray, elevation_rad: np.ndarray,
               cfg: ISACConfig) -> np.ndarray:
    """CRLB position standard deviation (Eq. 4, sigma_x = sigma_y).

    sigma^2 = c^2 sec^2(theta) / (8 pi^2 B_rms^2 gamma_echo)
    """
    c = 299_792_458.0
    sec2 = 1.0 / np.maximum(np.cos(elevation_rad) ** 2, 1e-12)
    var = (c ** 2) * sec2 / (8.0 * np.pi ** 2 * cfg.b_rms_hz ** 2
                             * np.maximum(snr, 1e-30))
    return np.sqrt(var)


def sense(ue_pos: np.ndarray, uav_pos: np.ndarray, rng: np.random.Generator,
          cfg: ISACConfig, phys: PhysicalConfig
          ) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Produce CRLB-noisy position observations.

    Returns
    -------
    z_hat : [K,3] noisy UE positions (altitude exact)
    snr : [K] echo SNR of the serving (strongest-echo) UAV
    sigma : [K] per-axis CRLB standard deviation
    serving_u : [K] index of the strongest-echo UAV
    """
    d_2d, d_3d = distances(ue_pos, uav_pos)
    snr_ku = echo_snr(d_3d, cfg)                                # [K,U]
    serving = np.argmax(snr_ku, axis=1)                         # [K]
    rows = np.arange(ue_pos.shape[0])
    snr_k = snr_ku[rows, serving]

    elevation = np.arctan2(uav_pos[serving, 2] - phys.h_ue_m,
                           np.maximum(d_2d[rows, serving], 1e-6))
    sigma = crlb_sigma(snr_k, elevation, cfg)

    noise = rng.normal(0.0, 1.0, size=(ue_pos.shape[0], 2)) * sigma[:, None]
    z_hat = ue_pos.copy()
    z_hat[:, :2] += noise                                       # Eq. (4)
    return z_hat, snr_k, sigma, serving
