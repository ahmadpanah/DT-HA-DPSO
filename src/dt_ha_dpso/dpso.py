"""DT-HA-DPSO: Digital-Twin-warm-started, Handover-Aware Discrete PSO.

Algorithm 1 of the paper.  The swarm is partitioned into
  * p = 1                : handover-preserving anchor, P(0)_1 = eta*(tau-1)
  * p = 2..NDT           : NDT-lookahead greedy seeds (Eq. 20)
  * p = NDT+1..NDPSO     : uniformly random diversity particles
Velocity update (Eq. 21) -> sigmoid Bernoulli sampling -> two-stage constraint
repair (multi-connectivity, then U2U/backhaul) -> fitness (Eq. 23).
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field

import numpy as np

from .config import Config
from .system import SlotContext, SlotResult, SystemModel


@dataclass
class DPSOResult:
    eta: np.ndarray
    flows: np.ndarray
    fitness_mbps: float
    best: SlotResult
    fitness_history: list[float] = field(default_factory=list)
    n_iter: int = 0
    n_evals: int = 0
    elapsed_s: float = 0.0


class DTHADPSO:
    def __init__(self, system: SystemModel, cfg: Config, seed: int = 0):
        self.system = system
        self.cfg = cfg
        self.rng = np.random.default_rng(seed)

    # ------------------------------------------------------------------
    # Seeding (Sec. III-B-1)
    # ------------------------------------------------------------------
    def _seed_swarm(self, ctx: SlotContext, warm_start: bool) -> np.ndarray:
        dp = self.cfg.dpso
        K, U = ctx.h2.shape
        seeds = np.zeros((dp.n_particles, K, U))

        if not warm_start:  # ablation: purely random initialisation
            for p in range(dp.n_particles):
                seeds[p] = self._random_particle(K, U)
            return seeds

        # p = 1: anchor (zero migration)
        if ctx.prev_eta is not None:
            seeds[0] = (ctx.prev_eta > 0).astype(float)
        else:
            seeds[0] = self._random_particle(K, U)

        # p = 2..NDT: NDT lookahead greedy, Eq. (20)
        cap = self.system.per_link_capacity(ctx.h2, ctx.beta, ctx.slice_of)
        omega = self.system.omega[ctx.slice_of][:, None]
        # Eq. (20): penalise *newly created* links (the migration a candidate
        # would trigger), retaining links already active at tau-1 for free.
        prev_active = (ctx.prev_eta > 0).astype(float) if ctx.prev_eta is not None \
            else np.zeros((K, U))
        score = omega * cap - 0.5 * self.cfg.sdn.xi_mig_bps * (1.0 - prev_active)

        n_greedy = max(dp.n_dt - 1, 0)
        for i in range(n_greedy):
            if i == 0:
                seeds[1 + i] = self._top_l_links(score, dp.max_links)
            else:  # greedy with randomised tie-breaking for diversity
                seeds[1 + i] = self._top_l_links(score * self.rng.uniform(0.9, 1.1, score.shape),
                                                 dp.max_links)

        for p in range(dp.n_dt, dp.n_particles):
            seeds[p] = self._random_particle(K, U)
        return seeds

    def _top_l_links(self, score: np.ndarray, l_max: int) -> np.ndarray:
        K, U = score.shape
        I = np.zeros((K, U))
        n_links = min(l_max, U)
        order = np.argsort(-score, axis=1)[:, :n_links]
        rows = np.arange(K)[:, None]
        I[rows, order] = 1.0
        return I

    def _random_particle(self, K: int, U: int) -> np.ndarray:
        I = np.zeros((K, U))
        n_links = self.rng.integers(1, min(self.cfg.dpso.max_links, U) + 1, size=K)
        for k in range(K):
            idx = self.rng.choice(U, size=n_links[k], replace=False)
            I[k, idx] = 1.0
        return I

    # ------------------------------------------------------------------
    # Constraint repair (Algorithm 1, lines 6-7)
    # ------------------------------------------------------------------
    def _repair(self, I: np.ndarray, V: np.ndarray) -> np.ndarray:
        """Enforce Eq. (9): sum_u eta = 1 and ||eta||_0 <= L_max."""
        l_max = min(self.cfg.dpso.max_links, I.shape[1])
        I = I.copy()
        rows = np.arange(I.shape[0])
        counts = I.sum(axis=1)

        empty = counts == 0                          # always cover the user
        if np.any(empty):
            I[rows[empty], np.argmax(V[empty], axis=1)] = 1.0

        over = counts > l_max                        # keep the L_max strongest
        if np.any(over):
            order = np.argsort(-V[over], axis=1)[:, :l_max]
            trimmed = np.zeros_like(I[over])
            trimmed[np.arange(order.shape[0])[:, None], order] = 1.0
            I[over] = trimmed
        return I

    @staticmethod
    def _normalise(I: np.ndarray) -> np.ndarray:
        """eta = I / sum_u I.  Works on a single [K,U] particle *and* on a
        stacked [P,K,U] swarm (hence normalising over the last axis)."""
        total = I.sum(axis=-1, keepdims=True)
        total = np.maximum(total, 1.0)
        return I / total

    # ------------------------------------------------------------------
    # Solver
    # ------------------------------------------------------------------
    def solve(self, ctx: SlotContext, warm_start: bool = True,
              n_iter: int | None = None) -> DPSOResult:
        t0 = time.perf_counter()
        dp = self.cfg.dpso
        K, U = ctx.h2.shape
        if n_iter is None:
            # Warm-started swarms converge in N^warm_max = 10 iterations, while
            # random initialisation needs N_max = 25 (Sec. III-E).
            n_iter = dp.n_iter if warm_start else dp.n_iter_cold

        seeds = self._seed_swarm(ctx, warm_start)
        V = (2.0 * seeds - 1.0)                       # seeded propensity
        I = seeds.copy()

        eta = self._normalise(I)
        pbest_I = I.copy()
        pbest_eta = eta.copy()
        pbest_fit = np.full(dp.n_particles, -np.inf)
        gbest_I, gbest_eta, gbest_fit = None, None, -np.inf
        gbest_res: SlotResult | None = None
        n_evals = 0
        history: list[float] = []

        def evaluate_particle(p: int) -> float:
            nonlocal n_evals
            res = self.system.evaluate(eta[p], ctx)
            n_evals += 1
            return res.fitness_mbps, res

        for p in range(dp.n_particles):
            fit, res = evaluate_particle(p)
            pbest_fit[p] = fit
            if fit > gbest_fit:
                gbest_fit, gbest_I, gbest_eta, gbest_res = fit, I[p].copy(), eta[p].copy(), res
        history.append(float(gbest_fit))

        for n in range(1, n_iter + 1):               # Eq. (21)
            r1 = self.rng.random((dp.n_particles, K, U))
            r2 = self.rng.random((dp.n_particles, K, U))
            V = (dp.omega * V
                 + dp.c1 * r1 * (pbest_I - I)
                 + dp.c2 * r2 * (gbest_I[None] - I))
            V = np.clip(V, -dp.v_clip, dp.v_clip)
            prob = 1.0 / (1.0 + np.exp(-V))
            I = (self.rng.random(prob.shape) < prob).astype(float)

            for p in range(dp.n_particles):
                I[p] = self._repair(I[p], V[p])      # line 6
                eta[p] = self._normalise(I[p])
                fit, res = evaluate_particle(p)      # lines 7-8
                if fit > pbest_fit[p]:
                    pbest_fit[p] = fit
                    pbest_I[p] = I[p].copy()
                    pbest_eta[p] = eta[p].copy()
                if fit > gbest_fit:
                    gbest_fit = fit
                    gbest_I = I[p].copy()
                    gbest_eta = eta[p].copy()
                    gbest_res = res
            history.append(float(gbest_fit))

        assert gbest_res is not None
        return DPSOResult(
            eta=gbest_eta,
            flows=gbest_res.flows,
            fitness_mbps=float(gbest_fit),
            best=gbest_res,
            fitness_history=history,
            n_iter=n_iter,
            n_evals=n_evals,
            elapsed_s=time.perf_counter() - t0,
        )
