"""Reproduction driver: run every variant, collect raw per-episode data and
render the LaTeX tables / pgfplots coordinates of Tables 3-4 and Figs. 3-5.

Everything a reported number depends on is written to ``results.json``: the
scale, the seeds, the variant flags and one record per evaluation episode.
"""

from __future__ import annotations

import json
import pathlib
from dataclasses import asdict, replace

import numpy as np

from .config import Config
from .marl.trainer import EpisodeStats, FeudalTrainer
from .variants import (SWEEP_VARIANTS, TABLE_VARIANTS, VARIANT_INDEX, Variant)

# ---------------------------------------------------------------------------
# Metric aggregation
# ---------------------------------------------------------------------------

_METRICS = (
    "rate_gbps", "ho_per_slot", "phi_sdn_mbps", "mean_latency_ms",
    "p99_latency_ms", "inner_ms", "d_acc_ms", "d_sw_ms", "d_mig_ms",
    "d_bh_ms", "d_e2e_urllc_ms", "p_drop_pct", "rho_mean", "jain",
    "p_prop_w", "p_nonprop_w",
    "n_u2u", "ho_cost_mbps", "u2u_cost_mbps",
)


def _derive(raw: dict, slots: int, slot_s: float = 1.0) -> dict:
    """Add the Table 3-4 aggregates that are ratios of per-episode totals."""
    out = dict(raw)
    out["sla_eMBB"], out["sla_URLLC"], out["sla_mMTC"] = raw["sla"]
    # Eq. (19) is bits per joule.  The steady-state value is
    # rate[bit/s] / power[W] = bit/J; it must not grow with the episode
    # length, so the number of slots cannot appear here.  (An earlier version
    # multiplied by the slot count and inflated EE by T, e.g. 200x at T=200.)
    bits_per_s = raw["rate_gbps"] * 1e9 * slot_s
    p_prop = raw["p_prop_w"]
    p_non = raw["p_nonprop_w"]
    out["ee_prop_mbit_per_j"] = bits_per_s / max(p_prop, 1e-9) / 1e6
    out["ee_tot_mbit_per_j"] = bits_per_s / max(p_prop + p_non, 1e-9) / 1e6
    out["p_tot_w"] = p_prop + p_non
    return out


def summarise(records: list[dict]) -> dict:
    """Mean and sample standard deviation over the evaluation episodes."""
    out: dict[str, float] = {"episodes": len(records)}
    for key in _METRICS + ("sla_eMBB", "sla_URLLC", "sla_mMTC",
                           "ee_prop_mbit_per_j", "ee_tot_mbit_per_j",
                           "p_tot_w"):
        vals = np.array([r[key] for r in records], dtype=float)
        vals = vals[np.isfinite(vals)]
        out[key] = float(vals.mean()) if vals.size else float("nan")
        out[key + "_std"] = (float(vals.std(ddof=1)) if vals.size > 1 else
                             float("nan"))
    return out


# ---------------------------------------------------------------------------
# One run
# ---------------------------------------------------------------------------


def scale_cfg(cfg: Config, n_uav: int, n_ue: int, slots: int) -> Config:
    return replace(cfg, physical=replace(cfg.physical, n_uav=n_uav, n_ue=n_ue,
                                         slots=slots))


def run_variant(cfg: Config, variant: Variant, train_episodes: int,
                eval_episodes: int, seed: int = 0, eval_seed: int = 90_000,
                log=None) -> dict:
    """Train ``variant`` on training seeds, then roll out unseen eval seeds."""
    model_cfg = variant.apply(cfg)
    trainer = FeudalTrainer(model_cfg, seed=seed, warm_start=variant.warm_start,
                            variant=variant)
    history = trainer.train(episodes=train_episodes, log=log)

    raw: list[dict] = []
    for ep in range(eval_episodes):                       # unseen seeds
        st: EpisodeStats = trainer.run_episode(seed=eval_seed + ep, learn=False,
                                               episode=0)
        raw.append(_derive(asdict(st), cfg.physical.slots,
                           cfg.physical.slot_s))
    return {
        "variant": variant.key,
        "label": variant.label,
        "flags": asdict(variant),
        "train_history": {k: [float(x) for x in v] for k, v in history.items()},
        "eval_raw": raw,
        "eval": summarise(raw),
    }


# ---------------------------------------------------------------------------
# LaTeX rendering
# ---------------------------------------------------------------------------


def _f(x: float, nd: int = 2) -> str:
    if x is None or not np.isfinite(x):
        return "--"
    return f"{x:.{nd}f}"


def _tex(label: str) -> str:
    """Escape the ampersand of labels such as 'w/o CF & Feudal'."""
    return label.replace("&", "\\&")


def _pct(x: float) -> str:
    return _f(100.0 * x, 2)


def _err(x: float) -> str:
    """pgfplots cannot parse 'nan'; a single episode has no error bar."""
    return _f(x, 3) if (x is not None and np.isfinite(x)) else "0"


def render_table3(rows: list[dict], meta: dict) -> str:
    head = (
        "\\begin{tabular}{lccccccccccc}\n\\toprule\n"
        "Algorithm & Rate & Std. & $\\mathrm{EE}_{\\mathrm{prop}}$ & "
        "$\\mathrm{EE}_{\\mathrm{tot}}$ & URLLC & eMBB & mMTC & Delay & HO & "
        "$\\Phi_{\\mathrm{SDN}}$ & Inner \\\\\n"
        " & (Gbps) & (Gbps) & (Mb/J) & (Mb/J) & SLA (\\%) & SLA (\\%) & "
        "SLA (\\%) & (ms) & (/slot) & (Mbps) & (ms) \\\\\n\\midrule\n"
    )
    body = []
    for r in rows:
        e = r["eval"]
        body.append(
            f"{_tex(r['label'])} & {_f(e['rate_gbps'])} & "
            f"{_f(e['rate_gbps_std'])} & {_f(e['ee_prop_mbit_per_j'])} & "
            f"{_f(e['ee_tot_mbit_per_j'])} & {_pct(e['sla_URLLC'])} & "
            f"{_pct(e['sla_eMBB'])} & {_pct(e['sla_mMTC'])} & "
            f"{_f(e['mean_latency_ms'])} & {_f(e['ho_per_slot'], 1)} & "
            f"{_f(e['phi_sdn_mbps'], 1)} & {_f(e['inner_ms'], 1)} \\\\")
    tail = "\\bottomrule\n\\end{tabular}\n"
    note = (f"% scale: U={meta['n_uav']}, K={meta['n_ue']}, T={meta['slots']}, "
            f"train={meta['train_episodes']} ep, eval={meta['eval_episodes']} "
            f"ep, seeds {meta['eval_seed']}..{meta['eval_seed'] + meta['eval_episodes'] - 1}\n")
    return note + head + "\n".join(body) + "\n" + tail


def render_table4(rows: list[dict], meta: dict) -> str:
    head = (
        "\\begin{tabular}{lcccccccccccccc}\n\\toprule\n"
        "Algorithm & $D_{\\mathrm{acc}}$ & $D_{\\mathrm{sw}}$ & "
        "$D_{\\mathrm{mig}}$ & $D_{\\mathrm{BH}}$ & $D^{\\mathrm{E2E}}$ & "
        "$P_{99}$ & $P^{\\mathrm{drop}}$ & Jain & "
        "$\\xi_{\\mathrm{mig}}N_{\\mathrm{HO}}$ & "
        "$\\xi_{\\mathrm{U2U}}N_{\\mathrm{U2U}}$ & $\\Phi_{\\mathrm{SDN}}$ & "
        "$P_{\\mathrm{prop}}$ & $P_{\\mathrm{non}}$ & $P_{\\mathrm{tot}}$ \\\\\n"
        " & (ms) & (ms) & (ms) & (ms) & (ms) & (ms) & (\\%) & & (Mbps) & "
        "(Mbps) & (Mbps) & (W) & (W) & (W) \\\\\n\\midrule\n"
    )
    tau = meta["tau_trans_ms"]
    body = []
    for r in rows:
        e = r["eval"]
        body.append(
            f"{_tex(r['label'])} & {_f(e['d_acc_ms'], 3)} & {_f(e['d_sw_ms'], 3)} & "
            f"{_f(e['d_mig_ms'], 3)} & {_f(e['d_bh_ms'] + tau, 3)} & "
            f"{_f(e.get('d_e2e_urllc_ms', e['mean_latency_ms']))} & "
            f"{_f(e['p99_latency_ms'])} & "
            f"{_f(e['p_drop_pct'])} & {_f(e['jain'], 3)} & "
            f"{_f(e['ho_cost_mbps'], 1)} & {_f(e['u2u_cost_mbps'], 1)} & "
            f"{_f(e['phi_sdn_mbps'], 1)} & {_f(e['p_prop_w'], 1)} & "
            f"{_f(e['p_nonprop_w'], 1)} & {_f(e['p_tot_w'], 1)} \\\\")
    return head + "\n".join(body) + "\n\\bottomrule\n\\end{tabular}\n"


def render_fig(curves: dict, xlabel: str, caption: str) -> str:
    """Self-contained pgfplots block for one sweep figure."""
    lines = [f"% {caption}", "\\begin{tikzpicture}", "\\begin{axis}[perfplot,",
             f"    xlabel={{{xlabel}}},",
             "    ylabel={Carried system sum-rate (Gbps)}]"]
    for c in curves.values():
        lines.append(f"% {c['label']}")
        lines.append("\\addplot+[error bars/.cd, y dir=both, y explicit] "
                     "coordinates {")
        for x, y, e in zip(c["x"], c["y"], c["yerr"]):
            lines.append(f"    ({x},{_f(y)}) +- (0,{_err(e)})")
        lines.append("};")
        lines.append(f"\\addlegendentry{{{c['label']}}}")
    lines += ["\\end{axis}", "\\end{tikzpicture}"]
    return "\n".join(lines) + "\n"


def write_dat(path: pathlib.Path, xs: list, ys: list, es: list,
              labels: list[str]) -> None:
    with path.open("w", encoding="utf-8") as fh:
        fh.write("# " + " ".join(labels) + "\n")
        for x, y, e in zip(xs, ys, es):
            fh.write(f"{x} {_f(y, 6)} {_err(e)}\n")


# ---------------------------------------------------------------------------
# Experiment plans
# ---------------------------------------------------------------------------


def run_tables(cfg: Config, meta: dict, out_dir: pathlib.Path,
               log=print) -> list[dict]:
    rows = []
    for v in TABLE_VARIANTS:
        log(f"[table] {v.key:14s} train={meta['train_episodes']} "
            f"eval={meta['eval_episodes']}")
        rows.append(run_variant(cfg, v, meta["train_episodes"],
                                meta["eval_episodes"], seed=0,
                                eval_seed=meta["eval_seed"],
                                log=lambda m: log(f"    {m}")))
    return rows


def run_sweep(cfg: Config, meta: dict, kind: str, log=print) -> dict:
    """kind = 'uav' (Fig. 4) or 'users' (Fig. 5)."""
    base = cfg
    points = (2, 4, 6, 8) if kind == "uav" else (50, 100, 150, 200, 250)
    curves: dict[str, dict] = {}
    for key in SWEEP_VARIANTS:
        v = VARIANT_INDEX[key]
        ys, es = [], []
        for p in points:
            c = (scale_cfg(base, p, meta["n_ue"], meta["sweep_slots"])
                 if kind == "uav"
                 else scale_cfg(base, meta["n_uav"], p, meta["sweep_slots"]))
            log(f"[sweep:{kind}] {key:12s} x={p}")
            res = run_variant(c, v, meta["sweep_train"], meta["sweep_eval"],
                              seed=1, eval_seed=meta["eval_seed"])
            ys.append(res["eval"]["rate_gbps"])
            es.append(res["eval"]["rate_gbps_std"])
            curves.setdefault(key, {"label": v.label})["points"] = list(
                zip(points, ys, es))
        curves[key]["x"] = list(points)
        curves[key]["y"] = ys
        curves[key]["yerr"] = es
    return curves


def write_results(out_dir: pathlib.Path, payload: dict) -> None:
    """Write results.json, keeping sections this run did not regenerate."""
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "results.json"
    if path.exists():
        old = json.loads(path.read_text(encoding="utf-8"))
        if not payload.get("tables"):
            payload["tables"] = old.get("tables", {})
        for tag, curves in old.get("figures", {}).items():
            payload.setdefault("figures", {}).setdefault(tag, curves)
    path.write_text(json.dumps(payload, indent=2, default=float),
                    encoding="utf-8")
