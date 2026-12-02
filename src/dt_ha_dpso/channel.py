"""3D urban propagation model (Sec. II-B, Eq. 7).

Vectorised over links [K, U].  All distances in metres, gains linear.
"""

from __future__ import annotations

import numpy as np

from .config import PhysicalConfig


def db_to_linear(db: np.ndarray | float) -> np.ndarray:
    return np.power(10.0, np.asarray(db, dtype=float) / 10.0)


def distances(ue_pos: np.ndarray, uav_pos: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Return (d_2D [K,U], d_3D [K,U]) between UEs [K,3] and UAVs [U,3]."""
    delta = ue_pos[:, None, :] - uav_pos[None, :, :]          # [K,U,3]
    d_2d = np.linalg.norm(delta[..., :2], axis=-1)            # [K,U]
    d_3d = np.linalg.norm(delta, axis=-1)                     # [K,U]
    return d_2d, d_3d


def los_probability(d_2d: np.ndarray, h_uav: np.ndarray, h_ue: float,
                    cfg: PhysicalConfig) -> np.ndarray:
    """Line-of-sight probability from Eq. (7).

    P_LoS = prod_{j=0..J} [1 - exp(-(h_u - (j+1/2)(h_u-h_ue)/(J+1))^2 / (2 sigma_b^2))]
    with J = floor(d_2D sqrt(alpha1 alpha2) / 1000) - 1, clipped at J >= 0
    (the paper's expression is negative for short links, which is unphysical).
    """
    d_2d = np.asarray(d_2d, dtype=float)
    h_uav = np.asarray(h_uav, dtype=float).reshape(1, -1)
    h_ue = float(h_ue)

    j_float = np.floor(d_2d * np.sqrt(cfg.alpha1 * cfg.alpha2) / 1000.0) - 1.0
    j_link = np.maximum(j_float, 0.0)                          # [K,U]
    j_max = int(np.max(j_link)) if j_link.size else 0

    p_los = np.ones_like(d_2d, dtype=float)
    for j in range(j_max + 1):
        a = h_uav - (j + 0.5) * (h_uav - h_ue) / (j_link + 1.0)   # [K,U]
        term = 1.0 - np.exp(-(a ** 2) / (2.0 * cfg.sigma_b_m ** 2))
        p_los = p_los * np.where(j_link >= j, term, 1.0)
    return np.clip(p_los, 0.0, 1.0)


def path_loss_db(p_los: np.ndarray, d_3d: np.ndarray, cfg: PhysicalConfig,
                 rng: np.random.Generator | None = None,
                 shadowing: bool = True,
                 chi: tuple[np.ndarray, np.ndarray] | None = None) -> np.ndarray:
    """Average path loss g_bar = P_LoS g_LoS + (1-P_LoS) g_NLoS [dB].

    ``chi`` supplies an externally tracked (e.g. AR(1)-correlated) shadowing
    state ``(chi_los, chi_nlos)`` in dB, which overrides fresh sampling.
    """
    d_3d = np.clip(np.asarray(d_3d, dtype=float), 1.0, None)
    log_d = 10.0 * np.log10(d_3d)

    if chi is not None:
        chi_los, chi_nlos = chi
    elif shadowing and rng is not None:
        chi_los = rng.normal(0.0, cfg.chi_los_db, size=d_3d.shape)
        chi_nlos = rng.normal(0.0, cfg.chi_nlos_db, size=d_3d.shape)
    else:  # expected value of the log-normal shadowing is 0 dB
        chi_los = np.zeros_like(d_3d)
        chi_nlos = np.zeros_like(d_3d)

    g_los = cfg.delta_los_db + cfg.eta_los * log_d + chi_los
    g_nlos = cfg.delta_nlos_db + cfg.eta_nlos * log_d + chi_nlos
    return p_los * g_los + (1.0 - p_los) * g_nlos


def channel_gain(ue_pos: np.ndarray, uav_pos: np.ndarray, cfg: PhysicalConfig,
                 rng: np.random.Generator | None = None,
                 shadowing: bool = True,
                 chi: tuple[np.ndarray, np.ndarray] | None = None
                 ) -> tuple[np.ndarray, np.ndarray]:
    """Return (h2 [K,U], P_LoS [K,U]) with h2 = 10^(-g_bar/10)."""
    d_2d, d_3d = distances(ue_pos, uav_pos)
    p_los = los_probability(d_2d, uav_pos[:, 2], cfg.h_ue_m, cfg)
    g_db = path_loss_db(p_los, d_3d, cfg, rng=rng, shadowing=shadowing, chi=chi)
    return db_to_linear(-g_db), p_los


def evolve_shadowing(chi: tuple[np.ndarray, np.ndarray], cfg: PhysicalConfig,
                     rng: np.random.Generator
                     ) -> tuple[np.ndarray, np.ndarray]:
    """AR(1) update of the shadowing state, one step per slot.

    chi(t+1) = a chi(t) + sqrt(1 - a^2) N(0, sigma_chi^2), keeping the marginal
    standard deviation equal to the paper's chi_LoS / chi_NLoS.
    """
    a = cfg.shadow_corr
    chi_los = a * chi[0] + np.sqrt(1.0 - a ** 2) * rng.normal(0.0, cfg.chi_los_db, chi[0].shape)
    chi_nlos = a * chi[1] + np.sqrt(1.0 - a ** 2) * rng.normal(0.0, cfg.chi_nlos_db, chi[1].shape)
    return chi_los, chi_nlos


def u2u_capacity(uav_pos: np.ndarray, cfg: PhysicalConfig) -> np.ndarray:
    """Distance-dependent mmWave U2U link capacity, Eq. (11), [U,U] in bps."""
    n_uav = uav_pos.shape[0]
    delta = uav_pos[:, None, :] - uav_pos[None, :, :]
    d = np.linalg.norm(delta, axis=-1)
    np.fill_diagonal(d, np.inf)

    g = db_to_linear(cfg.g_u2u_dbi)
    num = cfg.p_u2u_w * g ** 2 * cfg.lambda_mmwave_m ** 2
    den = ((4.0 * np.pi * d) ** 2) * db_to_linear(cfg.l_align) * cfg.n0_w_hz * cfg.b_u2u_hz
    snr = num / np.maximum(den, 1e-30)
    cap = cfg.b_u2u_hz * np.log2(1.0 + snr)
    cap = np.minimum(cap, cfg.c_u2u_max_bps)

    within = d <= cfg.r_u2u_m
    cap = np.where(within, cap, 0.0)
    np.fill_diagonal(cap, 0.0)
    assert cap.shape == (n_uav, n_uav)
    return cap
