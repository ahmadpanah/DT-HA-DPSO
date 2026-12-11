"""Experimental variants of the framework (Table 3 / Table 4 rows).

Each variant is a *configuration* of the single implementation: the same
environment, solver and learner run with one module switched off.  This keeps
every reported row on the identical traffic, channel and queueing model, which
is the property the reviewers asked to verify.

The external baselines of the paper (MAPPO-SCA, and the exact MADQN-DPSO of
[kuang2026joint]) are *not* re-implemented here; see ``EXTERNAL_BASELINES``.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

from .config import Config

# Static FDMA split used by the "w/o Dynamic Slicing" ablation (Sec. IV-A).
STATIC_SLICES: tuple[float, float, float] = (0.4, 0.3, 0.3)


@dataclass(frozen=True)
class Variant:
    """One row of the ablation study."""

    key: str
    label: str
    # --- modules that can be switched off ---------------------------------
    manager: bool = True          # adaptive HAP slice allocation
    goals: bool = True            # feudal 3D sub-goals + intrinsic reward
    counterfactual: bool = True   # Eq. (27) credit assignment
    ndt: bool = True              # GRU lookahead instead of raw ISAC
    attention: bool = True        # self-attention context (Eq. 25)
    # --- solver settings ---------------------------------------------------
    warm_start: bool = True       # Algorithm 1 warm start
    n_iter: int | None = None     # None -> config default for the mode
    max_links: int = 2            # L_max
    u2u: bool = True              # P4 U2U overflow routing

    def apply(self, cfg: Config) -> Config:
        """Return the config this variant trains and evaluates with."""
        dpso = replace(cfg.dpso, max_links=self.max_links)
        marl = replace(
            cfg.marl,
            kappa_cf=cfg.marl.kappa_cf if self.counterfactual else 0.0,
            lambda_feud=cfg.marl.lambda_feud if self.goals else 0.0,
        )
        return replace(cfg, dpso=dpso, marl=marl)


PROPOSED = Variant(key="proposed", label="Proposed DT-Feudal-MARL")

TABLE_VARIANTS: tuple[Variant, ...] = (
    PROPOSED,
    Variant("wo_dt", "w/o Digital Twin (noisy ISAC)", ndt=False),
    Variant("wo_warm", "w/o Warm-Start (random DPSO)", warm_start=False,
            n_iter=25),
    Variant("wo_slicing", "w/o Dynamic Slicing (static FDMA)", manager=False),
    Variant("wo_cf", "w/o Counterfactual Critic", counterfactual=False),
    Variant("wo_cf_feudal", "w/o CF & Feudal", counterfactual=False,
            goals=False),
    Variant("wo_multiconn", "w/o Multi-Conn (L_max = 1)", max_links=1,
            u2u=False),
    Variant("madqn_plus", "MADQN-DPSO+ (multi-conn/slicing proxy)",
            goals=False, counterfactual=False, warm_start=False, n_iter=25),
    Variant("madqn", "MADQN-DPSO (single-conn proxy)", manager=False,
            goals=False, counterfactual=False, ndt=False, warm_start=False,
            n_iter=25, max_links=1, u2u=False),
    Variant("dqn", "DQN-DPSO (no attention proxy)", manager=False, goals=False,
            counterfactual=False, ndt=False, attention=False, warm_start=False,
            n_iter=25, max_links=1, u2u=False),
)

# Not reproduced in this repository - see README "Known deviations".
EXTERNAL_BASELINES: tuple[str, ...] = (
    "MAPPO-SCA [ning2026channel]: needs a separate MAPPO + SCA solver.",
    "MADQN-DPSO [kuang2026joint]: the published architecture is not released; "
    "'madqn' is a proxy built from this code base.",
)

# Curves drawn in Figs. 3-5 (fewer curves than the manuscript to keep the
# reduced-scale sweep tractable).
SWEEP_VARIANTS: tuple[str, ...] = ("proposed", "madqn_plus", "madqn", "dqn")

VARIANT_INDEX = {v.key: v for v in TABLE_VARIANTS}
