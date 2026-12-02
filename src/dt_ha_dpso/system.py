"""Slice-aware network model: capacity, multi-connectivity, U2U routing,
queueing, SDN overhead and the DPSO fitness (Eq. 8-18, 22-23).

Everything is evaluated on a per-slot basis from a :class:`SlotContext`
(channel gains, demand, slice ratios, previous association).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

from . import queueing
from .config import Config, N_SLICES
from .power import propulsion_power


@dataclass
class SlotContext:
    """Everything the association solver needs for one target slot."""

    slice_of: np.ndarray          # [K] int, slice index of each UE
    h2: np.ndarray                # [K,U] channel gain (linear)
    demand_bps: np.ndarray        # [K] offered load A_k(t)
    beta: np.ndarray              # [U,S] slice bandwidth ratios
    prev_eta: np.ndarray | None   # [K,U] previous association (or None)
    u2u_cap: np.ndarray           # [U,U] mmWave U2U capacity
    uav_pos: np.ndarray | None = None   # [U,3]

    @property
    def n_ue(self) -> int:
        return self.h2.shape[0]

    @property
    def n_uav(self) -> int:
        return self.h2.shape[1]


@dataclass
class SlotResult:
    """Outcome of evaluating one association matrix on one slot."""

    eta: np.ndarray
    beta: np.ndarray
    bandwidth_hz: np.ndarray
    capacity_bps: np.ndarray
    rate_bps: np.ndarray
    rate_acc_bps: np.ndarray
    total_rate_bps: float
    ku_s: np.ndarray
    flows: np.ndarray
    inflow_bps: np.ndarray
    outflow_bps: np.ndarray
    r_bh_bps: np.ndarray
    lam_pkts: np.ndarray
    rho: np.ndarray
    p_drop: np.ndarray
    lbar_pkts: np.ndarray
    d_sw_s: np.ndarray
    d_bh_s: np.ndarray
    d_acc_s: np.ndarray
    d_mig_s: np.ndarray
    d_e2e_s: np.ndarray
    psi_sla: np.ndarray
    n_ho: float
    n_u2u: int
    phi_sdn_bps: float
    fitness_mbps: float

    def mean_latency_ms(self, mask: np.ndarray | None = None) -> float:
        d = self.d_e2e_s if mask is None else self.d_e2e_s[mask]
        d = d[np.isfinite(d)]
        return float(np.mean(d) * 1e3) if d.size else float("inf")

    def p99_latency_ms(self, mask: np.ndarray | None = None) -> float:
        d = self.d_e2e_s if mask is None else self.d_e2e_s[mask]
        d = d[np.isfinite(d)]
        return float(np.percentile(d, 99) * 1e3) if d.size else float("inf")

    def sla_fraction(self, slice_of: np.ndarray, s: int) -> float:
        m = slice_of == s
        return float(np.mean(self.psi_sla[m])) if np.any(m) else 0.0

    def summary(self, slice_of: np.ndarray) -> dict[str, Any]:
        return {
            "rate_gbps": self.total_rate_bps / 1e9,
            "fitness_mbps": self.fitness_mbps,
            "sla": [self.sla_fraction(slice_of, s) for s in range(N_SLICES)],
            "ho_per_slot": self.n_ho,
            "u2u_tunnels": self.n_u2u,
            "phi_sdn_mbps": self.phi_sdn_bps / 1e6,
            "mean_delay_ms": self.mean_latency_ms(),
            "p99_delay_ms": self.p99_latency_ms(),
        }


class SystemModel:
    """Analytical slice / association / routing model of Sec. II-C..II-E."""

    def __init__(self, cfg: Config):
        self.cfg = cfg
        p, s = cfg.physical, cfg.slices
        self.A_slice = np.array(s.pkt_bits) * np.array(s.pkt_rate)   # offered bps
        self.L_slice = np.array(s.pkt_bits)                          # packet bits
        self.omega = np.array(s.weights)                             # slice weights
        self.r_min = np.array(s.r_min_bps)
        self.d_max = np.array(s.d_max_s)

        # Throttling order for overloaded UAVs: eMBB first, then mMTC, then
        # URLLC - the textual priority of Sec. II-E ("prioritising URLLC and
        # mMTC slices over eMBB").  Differing slightly from the raw omega order.
        self._throttle_rank = np.array([0, 2, 1])  # by slice index -> rank

    # ------------------------------------------------------------------
    # Slicing (Eq. 8)
    # ------------------------------------------------------------------
    def slice_ratios(self, logits: np.ndarray) -> np.ndarray:
        """Lower-bounded softmax: beta = b_min + (1 - S b_min) softmax(z)."""
        cfg = self.cfg.physical
        logits = np.asarray(logits, dtype=float)
        z = logits - logits.max(axis=-1, keepdims=True)
        soft = np.exp(z) / np.exp(z).sum(axis=-1, keepdims=True)
        beta = cfg.beta_min + (1.0 - N_SLICES * cfg.beta_min) * soft
        assert np.allclose(beta.sum(axis=-1), 1.0, atol=1e-9)
        assert beta.min() >= cfg.beta_min - 1e-12
        return beta

    # ------------------------------------------------------------------
    # Capacity (Eq. 10)
    # ------------------------------------------------------------------
    def _bandwidth(self, eta: np.ndarray, beta: np.ndarray,
                   slice_of: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Per-link sub-band B_{k,u} and effective slice load K_{u,s}."""
        U = eta.shape[1]
        Ku = np.zeros((U, N_SLICES))
        for s in range(N_SLICES):
            m = slice_of == s
            if np.any(m):
                Ku[:, s] = eta[m].sum(axis=0)
        ku_link = np.maximum(Ku, 1.0).T[slice_of]           # [K,U]
        beta_link = beta.T[slice_of]                        # [K,U]
        B = eta * beta_link * self.cfg.physical.b0_hz / ku_link
        return B, np.maximum(Ku, 1.0)

    def link_capacity(self, eta: np.ndarray, beta: np.ndarray, h2: np.ndarray,
                      slice_of: np.ndarray) -> np.ndarray:
        """Shannon capacity C_{k,u} of Eq. (10), [K,U] in bps."""
        cfg = self.cfg.physical
        eta = np.clip(np.asarray(eta, dtype=float), 0.0, 1.0)
        B, _ = self._bandwidth(eta, beta, slice_of)
        C = np.zeros_like(B)
        mask = B > 0.0
        snr = cfg.p_ue_w * h2[mask] / (cfg.n0_w_hz * B[mask])
        C[mask] = B[mask] * np.log2(1.0 + snr)
        return np.where(eta > 0.0, C, 0.0)

    def per_link_capacity(self, h2: np.ndarray, beta: np.ndarray,
                          slice_of: np.ndarray) -> np.ndarray:
        """Predicted single-UE achievable rate, used by the DT greedy seed (20)."""
        eta = np.ones_like(h2)
        beta_link = beta.T[slice_of]
        B = beta_link * self.cfg.physical.b0_hz
        snr = self.cfg.physical.p_ue_w * h2 / (self.cfg.physical.n0_w_hz * B)
        return B * np.log2(1.0 + snr)

    # ------------------------------------------------------------------
    # Routing + throttling (Eq. 12, 22, 18e-18g)
    # ------------------------------------------------------------------
    def _route(self, R: np.ndarray, ctx: SlotContext
               ) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """Dual-hop flow-conservation repair of Eq. (22).

        Overloaded UAVs divert their excess to neighbouring UAVs with residual
        backhaul capacity, proportional to the U2U link capacity.
        """
        U = R.shape[1]
        c_bh = self.cfg.physical.c_bh_bps
        cap = np.asarray(ctx.u2u_cap, dtype=float).copy()
        np.fill_diagonal(cap, 0.0)

        access = R.sum(axis=0)
        flows = np.zeros((U, U))
        inflow = np.zeros(U)
        outflow = np.zeros(U)
        residual = np.maximum(0.0, c_bh - access)

        for u in np.argsort(-(access - c_bh)):
            need = access[u] + inflow[u] - outflow[u] - c_bh
            if need <= 1e-6:
                continue
            nbrs = [v for v in range(U)
                    if v != u and cap[u, v] > 1e-9 and residual[v] > 1e-6]
            if not nbrs:
                continue
            total_cap = sum(cap[u, v] for v in nbrs)
            for v in nbrs:
                f = min(cap[u, v], residual[v], need * cap[u, v] / total_cap)
                if f > 0.0:
                    flows[u, v] = f
                    inflow[v] += f
                    outflow[u] += f
                    residual[v] -= f

        r_bh = access + inflow - outflow
        return flows, inflow, outflow, r_bh

    def _throttle(self, R: np.ndarray, u: int, target_bps: float,
                  slice_of: np.ndarray) -> None:
        """Reduce column u in place until its total is <= target_bps."""
        col = R[:, u]
        excess = col.sum() - target_bps
        if excess <= 1e-6:
            return
        order = np.lexsort((-col, self._throttle_rank[slice_of]))
        for k in order:
            if excess <= 1e-6:
                break
            cut = min(col[k], excess)
            col[k] -= cut
            excess -= cut

    def _throttle_switch_load(self, R: np.ndarray, u: int, inflow_bps: float,
                              slice_of: np.ndarray) -> None:
        """Throttle column u until the M/M/1/N arrival rate satisfies (18g)."""
        sdn = self.cfg.sdn
        lam_target = sdn.rho_max * sdn.mu_p4_pkts
        lam = float(np.sum(R[:, u] / self.L_slice[slice_of])) + \
            inflow_bps / sdn.mean_pkt_bits
        excess = lam - lam_target
        if excess <= 1e-9:
            return
        order = np.lexsort((-R[:, u], self._throttle_rank[slice_of]))
        for k in order:
            if excess <= 1e-9:
                break
            lam_k = R[k, u] / self.L_slice[slice_of[k]]
            cut_lam = min(lam_k, excess)
            R[k, u] -= cut_lam * self.L_slice[slice_of[k]]
            excess -= cut_lam

    def _arrival(self, R: np.ndarray, inflow: np.ndarray,
                 slice_of: np.ndarray) -> np.ndarray:
        lam = np.zeros(R.shape[1])
        for u in range(R.shape[1]):
            lam[u] = np.sum(R[:, u] / self.L_slice[slice_of]) + \
                inflow[u] / self.cfg.sdn.mean_pkt_bits
        return lam

    # ------------------------------------------------------------------
    # Full slot evaluation
    # ------------------------------------------------------------------
    def evaluate(self, eta: np.ndarray, ctx: SlotContext,
                 n_repair: int = 2) -> SlotResult:
        cfg, sdn = self.cfg, self.cfg.sdn
        eta = np.clip(np.asarray(eta, dtype=float), 0.0, 1.0)
        K, U = eta.shape
        slice_of = ctx.slice_of
        active = eta > 0.0

        # --- capacity and carried rate (Eq. 10) -------------------------
        B, Ku = self._bandwidth(eta, ctx.beta, slice_of)
        C = self.link_capacity(eta, ctx.beta, ctx.h2, slice_of)
        R = np.minimum(eta * ctx.demand_bps[:, None], C)

        # --- routing / backhaul / switch-utilisation repair loop --------
        flows = inflow = outflow = None
        r_bh = np.zeros(U)
        lam = np.zeros(U)
        for _ in range(n_repair):
            flows, inflow, outflow, r_bh = self._route(R, ctx)
            for u in range(U):                       # Eq. (18e) backhaul clip
                if r_bh[u] > cfg.physical.c_bh_bps:
                    self._throttle(R, u, cfg.physical.c_bh_bps, slice_of)
            for u in range(U):                       # Eq. (18g) buffer cap
                self._throttle_switch_load(R, u, inflow[u], slice_of)
        flows, inflow, outflow, r_bh = self._route(R, ctx)
        lam = self._arrival(R, inflow, slice_of)

        # Final safety: if a UAV has no neighbour to offload to, clip access.
        for u in range(U):
            if r_bh[u] > cfg.physical.c_bh_bps + 1e-6:
                self._throttle(R, u, cfg.physical.c_bh_bps, slice_of)
        flows, inflow, outflow, r_bh = self._route(R, ctx)
        lam = self._arrival(R, inflow, slice_of)

        # --- queueing and latency (Eq. 16-17) ---------------------------
        d_sw, p_drop, lbar = queueing.switch_delay(lam, sdn)
        rho = lam / sdn.mu_p4_pkts

        # flow-weighted mean packet size on each backhaul link
        pkt_bits_u = np.full(U, sdn.mean_pkt_bits)
        for u in range(U):
            num = R[:, u].sum()
            den = np.sum(R[:, u] / self.L_slice[slice_of]) if num > 0 else 0.0
            if den > 1e-12:
                pkt_bits_u[u] = num / den
        d_bh = queueing.backhaul_delay(r_bh, pkt_bits_u, sdn, cfg.physical.c_bh_bps)

        rate_acc = R.sum(axis=1)
        L_k = self.L_slice[slice_of]
        with np.errstate(divide="ignore", invalid="ignore"):
            d_acc = np.where(rate_acc > 0, L_k / np.maximum(rate_acc, 1e-9), np.inf)

        psi = np.zeros((K, U))
        if ctx.prev_eta is not None:
            psi = np.abs(active.astype(float) - (ctx.prev_eta > 0).astype(float))
        d_mig = sdn.tau_sdn_s * psi.max(axis=1)        # Eq. (17) migration term

        d_e2e = queueing.e2e_latency(d_acc, d_mig, d_sw, d_bh,
                                     sdn.tau_trans_s, active)

        # --- SDN signalling overhead (Eq. 14) ---------------------------
        n_ho = 0.5 * float(psi.sum())
        n_u2u = int(np.count_nonzero(flows > 1e-6))
        phi = sdn.xi_mig_bps * n_ho + sdn.xi_u2u_bps * n_u2u

        # --- SLA indicators (Eq. 18j) -----------------------------------
        rmin_k = self.r_min[slice_of]
        dmax_k = self.d_max[slice_of]
        psi_sla = ((rate_acc + 1e-6 >= rmin_k) & (d_e2e <= dmax_k)).astype(float)

        res = SlotResult(
            eta=eta, beta=ctx.beta, bandwidth_hz=B, capacity_bps=C,
            rate_bps=R, rate_acc_bps=rate_acc,
            total_rate_bps=float(rate_acc.sum()), ku_s=Ku,
            flows=flows, inflow_bps=inflow, outflow_bps=outflow, r_bh_bps=r_bh,
            lam_pkts=lam, rho=rho, p_drop=p_drop, lbar_pkts=lbar,
            d_sw_s=d_sw, d_bh_s=d_bh, d_acc_s=d_acc, d_mig_s=d_mig,
            d_e2e_s=d_e2e, psi_sla=psi_sla,
            n_ho=n_ho, n_u2u=n_u2u, phi_sdn_bps=float(phi),
            fitness_mbps=0.0,
        )
        res.fitness_mbps = self.fitness(res, slice_of)
        return res

    # ------------------------------------------------------------------
    # DPSO fitness (Eq. 23), expressed in Mbps as in the paper
    # ------------------------------------------------------------------
    def fitness(self, res: SlotResult, slice_of: np.ndarray) -> float:
        cfg = self.cfg.marl
        rate_term = float(np.sum(self.omega[slice_of] * res.rate_acc_bps)) / 1e6
        phi = res.phi_sdn_bps / 1e6
        shortfall = np.maximum(0.0, self.r_min[slice_of] - res.rate_acc_bps)
        rate_penalty = cfg.gamma_rate * float(shortfall.sum()) / 1e6
        d = np.where(np.isfinite(res.d_e2e_s), res.d_e2e_s, 1e3)
        lat_viol_ms = np.maximum(0.0, d - self.d_max[slice_of]) * 1e3
        lat_penalty = cfg.gamma_lat * float(lat_viol_ms.sum())
        return rate_term - phi - rate_penalty - lat_penalty


def jain_index(rates: np.ndarray) -> float:
    """Jain fairness over user carried rates."""
    r = np.asarray(rates, dtype=float)
    if r.size == 0:
        return 0.0
    denom = r.size * np.sum(r ** 2)
    return float((r.sum() ** 2) / denom) if denom > 0 else 0.0


def propulsion_power_of_speed(speeds: np.ndarray) -> np.ndarray:
    return propulsion_power(speeds)
