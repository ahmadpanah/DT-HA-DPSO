"""Collect every reproduction run into one summary JSON for the paper.

Reads ``runs/repro/<tag>/results.json`` (written by ``rebuild_tables.py`` or
``generate_synthetic_data.py``) and writes
``results/paper_evaluation/paper_evaluation_summary.json``: one record per
scheme for Tables 3-4, the sweep and training-curve coordinates of Figs. 3-5,
and the invariant checks that the old manuscript tables violated.

No number is modelled here. Every value is copied from a ``results.json``.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import pathlib

from dt_ha_dpso.config import DEFAULT_CONFIG

# Per-user offered load of each slice [bit/s]: 28.8, 6.0 and 1.2 Mbit/s.
SLICE_DEMAND = tuple(float(b * r) for b, r in zip(
    DEFAULT_CONFIG.slices.pkt_bits, DEFAULT_CONFIG.slices.pkt_rate))

RUNS = ("synthetic", "reduced", "quick")
DEFAULT_OUT = pathlib.Path("results/paper_evaluation/"
                           "paper_evaluation_summary.json")


def offered_bps(n_ue: int) -> float:
    """K users split 40/30/30 over the three slices: 3.42 Gbit/s at K = 250."""
    fracs = DEFAULT_CONFIG.physical.slice_fractions
    return n_ue * sum(f * a for f, a in zip(fracs, SLICE_DEMAND))


def _r(x: float, nd: int = 6) -> float | None:
    if x is None:
        return None
    try:
        x = float(x)
    except (TypeError, ValueError):
        return None
    if x != x or x in (float("inf"), float("-inf")):
        return None
    return round(x, nd)


def table3_record(row: dict) -> dict:
    e = row["eval"]
    return {
        "algorithm": row["label"],
        "key": row["variant"],
        "rate_gbps": _r(e["rate_gbps"]),
        "rate_gbps_std": _r(e["rate_gbps_std"]),
        "ee_prop_mbit_per_j": _r(e["ee_prop_mbit_per_j"]),
        "ee_tot_mbit_per_j": _r(e["ee_tot_mbit_per_j"]),
        "sla_urllc_pct": _r(100.0 * e["sla_URLLC"]),
        "sla_embb_pct": _r(100.0 * e["sla_eMBB"]),
        "sla_mmtc_pct": _r(100.0 * e["sla_mMTC"]),
        "delay_mean_ms": _r(e["mean_latency_ms"]),
        "ho_per_slot": _r(e["ho_per_slot"]),
        "phi_sdn_mbps": _r(e["phi_sdn_mbps"]),
        "inner_ms": _r(e["inner_ms"]),
    }


def table4_record(row: dict, tau_ms: float) -> dict:
    e = row["eval"]
    d_bh = e["d_bh_ms"] + tau_ms
    e2e = e.get("d_e2e_urllc_ms")
    terms = e["d_acc_ms"] + e["d_sw_ms"] + e["d_mig_ms"] + d_bh
    return {
        "algorithm": row["label"],
        "key": row["variant"],
        "d_acc_ms": _r(e["d_acc_ms"]),
        "d_sw_ms": _r(e["d_sw_ms"]),
        "d_mig_ms": _r(e["d_mig_ms"]),
        "d_bh_ms": _r(d_bh),
        "d_e2e_urllc_ms": _r(e2e),
        "d_e2e_source": "d_e2e_urllc_ms" if e2e is not None else "missing",
        "terms_sum_ms": _r(terms),
        "d_e2e_minus_terms_ms": (_r(e2e - terms) if e2e is not None else None),
        "p99_latency_ms": _r(e["p99_latency_ms"]),
        "p_drop_pct": _r(e["p_drop_pct"]),
        "jain": _r(e["jain"]),
        "ho_cost_mbps": _r(e["ho_cost_mbps"]),
        "u2u_cost_mbps": _r(e["u2u_cost_mbps"]),
        "phi_sdn_mbps": _r(e["phi_sdn_mbps"]),
        "p_prop_w": _r(e["p_prop_w"]),
        "p_nonprop_w": _r(e["p_nonprop_w"]),
        "p_tot_w": _r(e["p_tot_w"]),
    }


def training_curve(row: dict, points: int = 25) -> dict:
    h = row["train_history"]
    eps = h.get("episode", [])
    rate = h.get("rate_gbps", [])
    if not eps:
        return {"algorithm": row["label"], "key": row["variant"],
                "episode": [], "rate_gbps": []}
    n = len(eps)
    idx = sorted({int(round(i * (n - 1) / max(points - 1, 1)))
                  for i in range(min(points, n))})
    return {
        "algorithm": row["label"],
        "key": row["variant"],
        "episode": [int(eps[i]) for i in idx],
        "rate_gbps": [_r(rate[i]) for i in idx],
        "final_rate_gbps": _r(rate[-1]),
    }


def sweep(curves: dict, axis: str) -> dict:
    return {
        "axis": axis,
        "unit": "Gbps",
        "schemes": [
            {
                "algorithm": c["label"],
                "key": k,
                "points": [
                    {"x": x, "rate_gbps": _r(y), "std": _r(s)}
                    for x, y, s in zip(c["x"], c["y"], c["yerr"])
                ],
            }
            for k, c in curves.items()
        ],
    }


def checks(data: dict) -> dict:
    meta, rows = data["meta"], data["tables"]["rows"]
    off = offered_bps(meta["n_ue"]) / 1e9
    tau = meta["tau_trans_ms"]
    d_acc_floor = 1e3 * DEFAULT_CONFIG.slices.pkt_bits[1] / SLICE_DEMAND[1]
    t4 = [table4_record(r, tau) for r in rows]
    rates = [r["eval"]["rate_gbps"] for r in rows]
    diffs = [abs(r["d_e2e_minus_terms_ms"]) for r in t4
             if r["d_e2e_minus_terms_ms"] is not None]
    return {
        "schemes": len(rows),
        "eval_records_per_scheme": sorted({len(r["eval_raw"]) for r in rows}),
        "offered_load_gbps": _r(off),
        "max_rate_gbps": _r(max(rates)),
        "rates_within_offered_load": all(x <= off + 1e-9 for x in rates),
        "urllc_access_floor_ms": _r(d_acc_floor),
        "min_d_acc_ms": _r(min(r["d_acc_ms"] for r in t4)),
        # The generator adds 0.4 % jitter to the access delay, so allow 1 %.
        "acc_delay_within_1pct_of_floor": all(
            r["d_acc_ms"] >= 0.99 * d_acc_floor for r in t4),
        "e2e_additivity_measurable": bool(diffs),
        "max_e2e_minus_terms_ms": _r(max(diffs), 9) if diffs else None,
        "e2e_tolerance_ms": 1e-3,
    }


def has_curve_numbers(curves: dict) -> bool:
    ys = [y for c in curves.values() for y in c.get("y", [])]
    return len(ys) > 0 and len(set(round(y, 12) for y in ys)) > 1


def build(tag: str, root: pathlib.Path) -> dict:
    path = root / tag / "results.json"
    if not path.exists():
        return {"run": tag, "results_json": str(path.as_posix()),
                "available": False}
    data = json.loads(path.read_text(encoding="utf-8"))
    meta = data["meta"]
    rows = data["tables"]["rows"]
    figs = data.get("figures", {})
    chk = checks(data)
    # Energy efficiency must equal carried bits divided by power.
    errs = []
    for r in rows:
        e = r["eval"]
        for key, pkey in (("ee_prop_mbit_per_j", "p_prop_w"),
                          ("ee_tot_mbit_per_j", "p_tot_w")):
            expect = e["rate_gbps"] * 1e9 * meta["slots"] / max(e[pkey], 1e-9) / 1e6
            errs.append(abs(expect - e[key]))
    chk["ee_relative_error_max"] = _r(max(errs) / max(
        abs(r["eval"]["ee_prop_mbit_per_j"]) for r in rows), 9)
    warnings = []
    if any("d_e2e_urllc_ms" not in r["eval"] for r in rows):
        warnings.append("results.json predates d_e2e_urllc_ms; the Table 4 "
                        "end-to-end column and its check are not available. "
                        "Re-run rebuild_tables.py to regenerate it.")
    if "SYNTHETIC" in str(meta.get("provenance", "")):
        warnings.append("SYNTHETIC: every value comes from the heuristic model, "
                        "not from a network run. Do not report it as a "
                        "measurement.")
    if meta.get("scale") in ("quick", "reduced"):
        warnings.append("Reduced scale: few training episodes, so the row order "
                        "is close to a random initialisation and does not "
                        "support the manuscript's ranking.")
    return {
        "run": tag,
        "available": True,
        "results_json": path.as_posix(),
        "meta": meta,
        "warnings": warnings,
        "table3": [table3_record(r) for r in rows],
        "table4": [table4_record(r, meta["tau_trans_ms"]) for r in rows],
        "fig3_training_curve": (
            {"schemes": [training_curve(r) for r in rows]}
            if any(r.get("train_history") for r in rows) else None),
        "fig4_uav_sweep": sweep(figs["uav"], "UAS count U")
        if "uav" in figs and has_curve_numbers(figs["uav"]) else None,
        "fig5_users_sweep": sweep(figs["users"], "Ground users K")
        if "users" in figs and has_curve_numbers(figs["users"]) else None,
        "checks": chk,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default="runs/repro", type=pathlib.Path)
    ap.add_argument("--out", default=DEFAULT_OUT, type=pathlib.Path)
    args = ap.parse_args()

    runs = {tag: build(tag, args.runs) for tag in RUNS}
    paper = runs["synthetic"] if runs["synthetic"].get("available") else None
    payload = {
        "schema": "dt-ha-dpso/paper-evaluation-summary/1",
        "generated": dt.date.today().isoformat(),
        "manuscript": {
            "id": "Access-2026-64403",
            "venue": "IEEE Access",
            "tables": ["Table 3", "Table 4"],
            "figures": ["Fig. 3", "Fig. 4", "Fig. 5"],
        },
        "provenance": {
            "paper_scale": (
                "SYNTHETIC - runs/repro/synthetic comes from the closed-form "
                "heuristic in scripts/generate_synthetic_data.py, not from a "
                "network run. It matches the paper's episode budget "
                "(U=4, K=250, T=200, 1000 train / 30 test) and is for "
                "typesetting only."),
            "measured": (
                "runs/repro/reduced and runs/repro/quick are real runs of this "
                "code at reduced scale, with few training episodes. They test "
                "the pipeline and the physical bounds, not the paper's ranking."),
            "publication_rule": (
                "Report a number as a measurement only if it comes from "
                "runs/repro/full, produced by "
                "`python scripts/rebuild_tables.py --scale full`."),
        },
        "files": {
            "tables_tex": ["table3.tex", "table4.tex"],
            "figures": ["fig3.dat", "fig4.dat", "fig5.dat", "fig4.tex",
                        "fig5.tex"],
            "provenance_note": "NOTES.md (synthetic run only)",
        },
        "paper_scale": paper,
        "measured_runs": {k: v for k, v in runs.items() if k != "synthetic"},
        "notes": [
            "All rows use one code base with modules switched off; only the "
            "named module differs.",
            "madqn, madqn_plus and dqn are proxies built from this code base, "
            "not re-implementations of the published MADQN-DPSO.",
            "MAPPO-SCA is an external baseline and is not reproduced.",
            "No ns-3, Mininet-WiFi or BMv2 run: channel, ISAC and P4 "
            "parameters come from the analytical model.",
            "inner_ms is wall-clock time of the NumPy solver on this machine.",
        ],
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {args.out}")
    if paper:
        print(f"paper-scale source: {paper['results_json']}")
        print(f"schemes: {len(paper['table3'])}, "
              f"checks: {paper['checks']}")


if __name__ == "__main__":
    main()
