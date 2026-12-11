"""Measured parallel evaluation of every Table 3-4 scheme.

This runs the real model (no closed-form substitute): each scheme trains in its
own process, then rolls out unseen test episodes, and every per-episode record
is kept so the tables, the statistics and the raw logs can be re-checked.

Output, under ``--out`` (default ``results/paper_evaluation``):

  paper_evaluation_summary.json   scale, timing, Table 3/4 numbers, per-episode
                                  records, Wilcoxon/Holm tests
  results.json                    same schema ``render_tables.py`` reads
  table3.tex, table4.tex          ready-to-paste LaTeX
  per_episode/<scheme>.csv        one row per unseen test episode

Defaults are the paper configuration (U=4, K=250, T=200, 200 train and 30
test episodes).  Measured cost on an 8-core CPU: about 1 s per simulated slot,
so one scheme needs ~13-19 h of CPU and all 10 schemes ~1 day with 6 workers.
Start smaller to test the pipeline:
    python scripts/run_parallel_paper_eval.py --ue 120 --slots 25 \\
        --train-eps 40 --eval-eps 30 --workers 7
"""

from __future__ import annotations

import argparse
import concurrent.futures as cf
import csv
import datetime as dt
import json
import math
import os
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import numpy as np  # noqa: E402
import torch  # noqa: E402

from dt_ha_dpso import experiments as ex  # noqa: E402
from dt_ha_dpso.config import DEFAULT_CONFIG  # noqa: E402
from dt_ha_dpso.variants import TABLE_VARIANTS, VARIANT_INDEX  # noqa: E402

TEST_METRICS = (
    "rate_gbps", "ee_prop_mbit_per_j", "ee_tot_mbit_per_j",
    "sla_URLLC", "sla_eMBB", "sla_mMTC", "mean_latency_ms",
    "ho_per_slot", "phi_sdn_mbps",
)


# ---------------------------------------------------------------------------
# One scheme, in its own process
# ---------------------------------------------------------------------------

def run_scheme(job: dict) -> dict:
    torch.set_num_threads(1)
    key, meta = job["key"], job["meta"]
    variant = VARIANT_INDEX[key]
    from dt_ha_dpso.sim_inputs import apply_to_config, load_overrides
    _base = apply_to_config(DEFAULT_CONFIG, load_overrides())
    cfg = ex.scale_cfg(_base, meta["n_uav"], meta["n_ue"],
                       meta["slots"])
    t0 = time.perf_counter()
    res = ex.run_variant(cfg, variant, meta["train_episodes"],
                         meta["eval_episodes"], seed=0,
                         eval_seed=meta["eval_seed"])
    res["wall_s"] = time.perf_counter() - t0
    res["slot_s"] = cfg.physical.slot_s
    print(f"[done] {key:14s} rate={res['eval']['rate_gbps']:.3f} Gbps "
          f"in {res['wall_s']:.0f} s", flush=True)
    return res


# ---------------------------------------------------------------------------
# Paired statistics
# ---------------------------------------------------------------------------

def wilcoxon_two_sided(x: np.ndarray, y: np.ndarray) -> float:
    try:
        from scipy.stats import wilcoxon
        if np.allclose(x, y):
            return 1.0
        return float(wilcoxon(x, y, alternative="two-sided").pvalue)
    except ImportError:
        d = x - y
        d = d[np.abs(d) > 1e-12]
        n = d.size
        if n == 0:
            return 1.0
        ranks = np.argsort(np.argsort(np.abs(d))) + 1.0
        w_pos = float(ranks[d > 0].sum())
        mu = n * (n + 1.0) / 4.0
        sigma = math.sqrt(n * (n + 1.0) * (2.0 * n + 1.0) / 24.0)
        return float(math.erfc(abs(w_pos - mu) / max(sigma, 1e-12)
                               / math.sqrt(2.0)))


def holm(pvals: list[float]) -> list[float]:
    m = len(pvals)
    order = np.argsort(pvals)
    adj = np.zeros(m)
    run = 0.0
    for r, i in enumerate(order):
        run = max(run, min(1.0, pvals[i] * (m - r)))
        adj[i] = run
    return adj.tolist()


def paired_cohens_d(x: np.ndarray, y: np.ndarray) -> float:
    diff = x - y
    sd = float(np.std(diff, ddof=1)) if diff.size > 1 else 0.0
    return float(np.mean(diff) / sd) if sd > 1e-12 else float("inf")


def correct_ee(rows: list[dict], meta: dict) -> None:
    """Recompute Eq. (19) from stored rate and power.

    EE = rate[bit/s] / power[W], so it does not depend on the episode length.
    Older runs stored ``rate * T / power``, which is T times too large
    (200x at T = 200).  The per-episode rate and power are kept in the raw
    records, so the correct value needs no new simulation.
    """
    slot_s = float(meta.get("slot_s", 1.0))
    for r in rows:
        recs = r["eval_raw"]
        for rec in recs:
            p_prop = max(float(rec["p_prop_w"]), 1e-9)
            p_tot = max(p_prop + float(rec["p_nonprop_w"]), 1e-9)
            bits_per_s = float(rec["rate_gbps"]) * 1e9 * slot_s
            rec["ee_prop_mbit_per_j"] = bits_per_s / p_prop / 1e6
            rec["ee_tot_mbit_per_j"] = bits_per_s / p_tot / 1e6
        for key in ("ee_prop_mbit_per_j", "ee_tot_mbit_per_j"):
            vals = np.array([rec[key] for rec in recs], dtype=float)
            r["eval"][key] = float(vals.mean())
            r["eval"][key + "_std"] = (float(vals.std(ddof=1))
                                        if vals.size > 1 else float("nan"))


def statistics(rows: list[dict], slots: int) -> dict:
    by_key = {r["variant"]: r for r in rows}
    prop = by_key.get("proposed")
    if prop is None:
        return {}
    out: dict[str, dict] = {}
    pairs = []
    for r in rows:
        if r["variant"] == "proposed":
            continue
        for met in TEST_METRICS:
            x = np.array([e[met] for e in prop["eval_raw"]], dtype=float)
            y = np.array([e[met] for e in r["eval_raw"]], dtype=float)
            pairs.append((r["variant"], met, wilcoxon_two_sided(x, y),
                          paired_cohens_d(x, y)))
    for (key, met, p, d), p_h in zip(pairs, holm([q[2] for q in pairs])):
        out.setdefault(key, {})[met] = {
            "p_raw": round(p, 8), "p_holm": round(p_h, 8),
            "cohens_d": None if not np.isfinite(d) else round(d, 6),
            "n_pairs": len(prop["eval_raw"]),
        }
    return out


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int,
                    default=max(1, (os.cpu_count() or 4) - 1))
    ap.add_argument("--uav", type=int, default=4)          # paper: U = 4
    ap.add_argument("--ue", type=int, default=250)         # paper: K = 250
    ap.add_argument("--slots", type=int, default=200)      # paper: T = 200
    ap.add_argument("--train-eps", type=int, default=200)
    ap.add_argument("--eval-eps", type=int, default=30)
    ap.add_argument("--eval-seed", type=int, default=90_000)
    ap.add_argument("--out", type=pathlib.Path,
                    default=pathlib.Path("results/paper_evaluation"))
    ap.add_argument("--from-results", type=pathlib.Path, default=None,
                    help="re-render an existing results.json without "
                         "simulating (applies the EE correction)")
    args = ap.parse_args()

    if args.from_results is not None:
        payload = json.loads(args.from_results.read_text(encoding="utf-8"))
        meta = payload["meta"]
        rows = payload["tables"]["rows"]
        correct_ee(rows, meta)
        timing = payload.get("timing") or derive_timing(rows, meta)
        write_outputs(args.out, meta, rows, timing,
                      float(timing.get("wall_s") or 0.0))
        return

    meta = {
        "n_uav": args.uav,
        "n_ue": args.ue,
        "slots": args.slots,
        "slot_s": DEFAULT_CONFIG.physical.slot_s,
        "train_episodes": args.train_eps,
        "eval_episodes": args.eval_eps,
        "eval_seed": args.eval_seed,
        "tau_trans_ms": round(DEFAULT_CONFIG.sdn.tau_trans_s * 1e3, 6),
        "scale": "measured",
        "provenance": ("MEASURED - real run of src/dt_ha_dpso on this "
                       "machine; no closed-form or synthetic values"),
    }
    args.out.mkdir(parents=True, exist_ok=True)
    ckpt_dir = args.out / "checkpoints"
    ckpt_dir.mkdir(exist_ok=True)

    jobs = [{"key": v.key, "meta": meta} for v in TABLE_VARIANTS]
    t_start = time.perf_counter()
    results: list[dict] = []
    print(f"[start] {len(jobs)} schemes, workers={args.workers}, "
          f"U={args.uav} K={args.ue} T={args.slots}, "
          f"train={args.train_eps}, test={args.eval_eps}", flush=True)
    with cf.ProcessPoolExecutor(max_workers=args.workers) as pool:
        for res in pool.map(run_scheme, jobs):
            results.append(res)
            elapsed = time.perf_counter() - t_start
            print(f"[{len(results)}/{len(jobs)}] {res['variant']:14s} "
                  f"wall={res['wall_s']:.0f}s total={elapsed:.0f}s", flush=True)
    wall_total = time.perf_counter() - t_start

    rows_out = [{k: r[k] for k in ("variant", "label", "flags",
                                   "train_history", "eval_raw", "eval",
                                   "wall_s")}
                for r in results]
    correct_ee(rows_out, meta)

    slots_run = (sum(meta["train_episodes"] + meta["eval_episodes"]
                     for _ in results) * meta["slots"])
    timing = {
        "wall_s": round(wall_total, 1),
        "wall_per_scheme_s": round(float(np.mean([r["wall_s"] for r in results])), 1),
        "workers": args.workers,
        "slots_simulated": slots_run,
        "measured_ms_per_slot": round(
            1e3 * sum(r["wall_s"] for r in results) / max(slots_run, 1), 1),
        "slots_per_scheme": (meta["train_episodes"] + meta["eval_episodes"])
                            * meta["slots"],
    }
    write_outputs(args.out, meta, rows_out, timing, wall_total)


def derive_timing(rows: list[dict], meta: dict) -> dict:
    """Recompute the cost block from the per-scheme wall times."""
    walls = [float(r["wall_s"]) for r in rows if r.get("wall_s")]
    if not walls:
        return {}
    per_scheme = (meta["train_episodes"] + meta["eval_episodes"]) * meta["slots"]
    slots = per_scheme * len(walls)
    return {
        "wall_per_scheme_s": round(float(np.mean(walls)), 1),
        "cpu_s_total": round(float(np.sum(walls)), 1),
        "slots_simulated": slots,
        "measured_ms_per_slot": round(1e3 * float(np.sum(walls)) / slots, 1),
        "slots_per_scheme": per_scheme,
    }


def write_outputs(out_dir: pathlib.Path, meta: dict, rows: list[dict],
                  timing: dict, wall_total: float) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    ep_dir = out_dir / "per_episode"
    ep_dir.mkdir(exist_ok=True)
    for r in rows:
        recs = r["eval_raw"]
        if not recs:
            continue
        with (ep_dir / f"{r['variant']}.csv").open("w", newline="",
                                                    encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(recs[0].keys()))
            w.writeheader()
            w.writerows(recs)

    tables = {"rows": rows}
    (out_dir / "table3.tex").write_text(ex.render_table3(rows, meta),
                                         encoding="utf-8")
    (out_dir / "table4.tex").write_text(ex.render_table4(rows, meta),
                                         encoding="utf-8")

    # Fig. 3: training convergence of the representative schemes.
    conv_keys = ("proposed", "wo_cf_feudal", "madqn")
    conv = [r for r in rows if r["variant"] in conv_keys]
    if conv:
        with (ep_dir.parent / "fig3.dat").open("w", encoding="utf-8") as fh:
            for r in conv:
                hist = r.get("train_history", {}).get("rate_gbps", [])
                if not hist:
                    continue
                fh.write(f"# {r['label']}\n")
                for x, y in enumerate(hist, start=1):
                    fh.write(f"{x} {float(y):.4f}\n")
                fh.write("\n")
        (ep_dir.parent / "fig3.tex").write_text(
            "\n".join(f"% {r['label']}: see fig3.dat" for r in conv) + "\n",
            encoding="utf-8")

    payload = {
        "schema": "dt-ha-dpso/paper-evaluation-summary/2",
        "generated": dt.date.today().isoformat(),
        "manuscript": {"id": "Access-2026-64403", "venue": "IEEE Access"},
        "meta": meta,
        "timing": timing,
        "tables": tables,
        "statistics": statistics(rows, meta["slots"]),
        "notes": [
            "Every value is a run of the code in src/dt_ha_dpso on this "
            "machine. There are no modelled or synthetic numbers.",
            "Rows are the same code with one module switched off, so only "
            "that module differs.",
            "madqn, madqn_plus and dqn are proxies of MADQN-DPSO built from "
            "this code base; MAPPO-SCA is not reproduced.",
            "No ns-3, Mininet-WiFi or BMv2 is used; channel, ISAC and P4 "
            "parameters come from the analytical model.",
            "inner_ms is wall-clock time of the NumPy solver on this machine.",
            "Wilcoxon signed-rank and Holm-Bonferroni use the paired unseen "
            "test episodes of each scheme against the proposed scheme.",
        ],
    }
    out_json = out_dir / "paper_evaluation_summary.json"
    out_json.write_text(json.dumps(payload, indent=2, default=float),
                        encoding="utf-8")
    (out_dir / "results.json").write_text(
        json.dumps({"meta": meta, "tables": tables, "timing": timing},
                   indent=2, default=float), encoding="utf-8")
    print(f"\nmeasured results: {out_json}")
    if timing:
        print(f"wall {wall_total:.0f} s, "
              f"{timing['measured_ms_per_slot']:.0f} ms per simulated slot")


if __name__ == "__main__":
    main()
