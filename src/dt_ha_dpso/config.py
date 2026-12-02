"""Typed hyper-parameter configuration.

All defaults reproduce the primary experiment of the paper (Sec. IV-A, Table 2):
U = 4 UAVs, K = 250 ground UEs, T = 200 slots of Ts = 1.0 s, HAP at 20 km.

Units are SI (metres, seconds, hertz, watts, bits) unless a field name carries
an explicit suffix (``_bps``, ``_db``, ``_ms`` ...).  The paper mixes Mbps /
kbits / ms in several displayed equations; every such quantity is converted to
SI at the module boundary and converted back only for reporting.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import Tuple

SLICE_NAMES: Tuple[str, ...] = ("eMBB", "URLLC", "mMTC")
N_SLICES: int = len(SLICE_NAMES)


@dataclass(frozen=True)
class PhysicalConfig:
    """Topology, radio and mobility parameters (Table 2, Sec. II-A/II-B)."""

    # --- Geometry / kinematics -------------------------------------------
    area_m: float = 1000.0              # 1000 x 1000 m^2 urban area
    h_ue_m: float = 1.5                 # UE height (~h_k)
    H_hap_m: float = 20_000.0           # HAP altitude 20 km
    h_min_m: float = 22.5               # UAV altitude lower bound
    h_max_m: float = 150.0              # UAV altitude upper bound
    v_max: float = 15.0                 # UAV max speed [m/s]
    v_ue_min: float = 0.0
    v_ue_max: float = 1.3               # UE speed bound [m/s]
    gm_alpha: float = 0.85              # Gauss-Markov memory (Sec. II-A)
    d_min_m: float = 30.0               # inter-UAV safety distance
    slot_s: float = 1.0                 # Ts
    slots: int = 200                    # T
    n_uav: int = 4                      # U
    n_ue: int = 250                     # K
    macro_interval: int = 5             # Delta T (slots)

    # --- Spectrum / access ------------------------------------------------
    b0_hz: float = 80e6                 # B0
    beta_min: float = 0.10              # per-slice bandwidth floor
    c_bh_bps: float = 0.95e9            # C^BH_{u,HAP}
    c_u2u_max_bps: float = 400e6        # C^max_U2U
    b_u2u_hz: float = 400e6             # mmWave U2U channel bandwidth (gap)
    p_u2u_w: float = 0.1               # 20 dBm U2U transmit power (gap)
    g_u2u_dbi: float = 20.0             # U2U antenna gain (gap)
    lambda_mmwave_m: float = 5e-3       # 60 GHz carrier (gap)
    l_align: float = 3.0                # beam-alignment margin [dB]
    r_u2u_m: float = 450.0              # U2U mesh range R_U2U
    p_ue_w: float = 0.251               # 24 dBm uplink power P_k

    # --- Propagation (3GPP-style 3D urban model, Sec. II-B) ---------------
    n0_w_hz: float = 3.9810717055349722e-21   # -174 dBm/Hz
    delta_los_db: float = 46.4
    delta_nlos_db: float = 56.4
    eta_los: float = 2.0
    eta_nlos: float = 3.0
    chi_los_db: float = 5.8
    chi_nlos_db: float = 8.7
    # Al-Hourani LoS-probability fit constants (Eq. 7).  The paper does not
    # print (alpha1, alpha2, sigma_b); these defaults were chosen so that
    # Eq. (7) yields a monotone, physically plausible LoS probability
    # (P_LoS ~ 0.92 at 300 m, ~0.3 at 800 m for a 100 m UAV).
    alpha1: float = 1.6
    alpha2: float = 110.0
    sigma_b_m: float = 8.0
    # Temporal correlation of the log-normal shadowing (paper does not state
    # it; independent per-slot draws destroy association stability).  The AR(1)
    # state is also what the DT lookahead uses as its channel prediction.
    shadow_corr: float = 0.9

    # --- Non-propulsion power (Eq. 19, Table 4) ---------------------------
    p_rf_isac_w: float = 12.5           # per UAV RF/ISAC transceiver
    p_comp_w: float = 18.0              # per UAV P4/edge compute
    p_ctrl_hap_w: float = 65.0          # HAP controller compute

    # --- Slice traffic mix (Sec. IV-A) ------------------------------------
    slice_fractions: Tuple[float, float, float] = (0.4, 0.3, 0.3)


@dataclass(frozen=True)
class ISACConfig:
    """6G ISAC echo sensing (Eq. 3-4, Table 2)."""

    p_isac_w: float = 1.0               # 30 dBm
    g_isac_dbi: float = 18.0
    lambda_c_m: float = 0.06            # 5 GHz
    sigma_rcs_m2: float = 1.0
    l_clutter_db: float = 23.0
    b_rms_hz: float = 40e6


@dataclass(frozen=True)
class SDNConfig:
    """P4 data plane and southbound control plane (Eq. 13-17, Table 2)."""

    tau_p4_s: float = 0.217e-3          # match-action traversal
    tau_sdn_s: float = 1.8e-3           # flow-table installation
    tau_prop_s: float = 0.067e-3        # 20 km speed-of-light
    tau_frame_s: float = 1.533e-3       # TDD frame alignment / FEC
    mu_p4_pkts: float = 1.0e5           # service rate [pkts/s]
    n_buf: int = 200                    # buffer size [pkts]
    rho_max: float = 0.92               # switch utilisation cap (18g)
    rho_bh_max: float = 0.985           # backhaul utilisation cap
    xi_mig_bps: float = 1.5e6           # migration cost [Mbps]
    xi_u2u_bps: float = 0.5e6           # U2U tunnel cost [Mbps]
    mean_pkt_bits: float = 10_000.0     # mean relay packet size

    @property
    def tau_trans_s(self) -> float:
        return self.tau_prop_s + self.tau_frame_s


@dataclass(frozen=True)
class SliceConfig:
    """Per-slice SLA / traffic parameters (Sec. II-C, IV-A, Table 2)."""

    weights: Tuple[float, float, float] = (1.0, 2.5, 0.8)
    r_min_bps: Tuple[float, float, float] = (25e6, 5e6, 1e6)
    d_max_s: Tuple[float, float, float] = (50e-3, 5e-3, 100e-3)
    pkt_bits: Tuple[float, float, float] = (24_000.0, 4_000.0, 2_000.0)
    pkt_rate: Tuple[float, float, float] = (1200.0, 1500.0, 600.0)


@dataclass(frozen=True)
class DTConfig:
    """Network Digital Twin (Eq. 5-6, Table 2)."""

    window: int = 8                     # Hw
    hidden: int = 64                    # d_DT
    layers: int = 2
    lambda_kin: float = 0.20
    lr: float = 1e-3


@dataclass(frozen=True)
class DPSOConfig:
    """DT-HA-DPSO inner loop (Algorithm 1, Table 2)."""

    n_particles: int = 30               # N_DPSO
    n_dt: int = 15                      # p = 2..15 are DT-greedy (Fig. 2)
    n_iter: int = 10                    # N^warm_max
    n_iter_cold: int = 25               # N_max when warm-start is disabled
    omega: float = 0.72
    c1: float = 1.49
    c2: float = 1.49
    v_clip: float = 6.0
    max_links: int = 2                  # L_max


@dataclass(frozen=True)
class MARLConfig:
    """Feudal counterfactual MARL (Eq. 24-28, Table 2)."""

    episodes: int = 1000
    gamma: float = 0.999
    lr: float = 1e-3
    batch: int = 128
    buffer: int = 5000
    b_min: int = 512
    sync_every: int = 10
    eps_start: float = 0.9
    eps_end: float = 0.05
    eps_decay_episodes: int = 200
    lambda_feud: float = 0.25
    kappa_cf: float = 0.20
    zeta_e: float = 2.5e-3              # propulsion penalty [1/W]
    gamma_rate: float = 10.0
    gamma_lat: float = 50.0
    d_x: int = 64
    worker_hidden: Tuple[int, ...] = (128, 256, 128)
    manager_hidden: Tuple[int, ...] = (128, 64)
    tau_ent: float = 0.10
    n_actions: int = 7
    cf_baseline_target_net: bool = True  # Eq. (27) uses theta^- for baseline
    grad_clip: float = 10.0


@dataclass(frozen=True)
class Config:
    physical: PhysicalConfig = field(default_factory=PhysicalConfig)
    isac: ISACConfig = field(default_factory=ISACConfig)
    sdn: SDNConfig = field(default_factory=SDNConfig)
    slices: SliceConfig = field(default_factory=SliceConfig)
    dt: DTConfig = field(default_factory=DTConfig)
    dpso: DPSOConfig = field(default_factory=DPSOConfig)
    marl: MARLConfig = field(default_factory=MARLConfig)

    def evolve(self, **blocks) -> "Config":
        """Return a copy with selected sub-configs replaced."""
        return replace(self, **blocks)


DEFAULT_CONFIG = Config()
"""Paper's primary configuration (U = 4, K = 250, T = 200)."""


def small_config(n_uav: int = 3, n_ue: int = 12, slots: int = 6) -> Config:
    """Tiny but structurally identical configuration for tests / smoke runs."""
    base = DEFAULT_CONFIG
    physical = replace(base.physical, n_uav=n_uav, n_ue=n_ue, slots=slots,
                       macro_interval=2, b0_hz=80e6)
    dpso = replace(base.dpso, n_particles=8, n_dt=4, n_iter=4)
    marl = replace(base.marl, episodes=2, batch=8, buffer=256, b_min=8,
                   sync_every=2, worker_hidden=(32, 32), manager_hidden=(32,),
                   d_x=16, eps_decay_episodes=2)
    dt = replace(base.dt, window=4, hidden=16)
    return replace(base, physical=physical, dpso=dpso, marl=marl, dt=dt)
