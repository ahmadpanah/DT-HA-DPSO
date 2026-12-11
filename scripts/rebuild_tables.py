"""Rebuild Tables 3-4 and Figs. 3-5 from actual runs.

Examples
--------
    python scripts/rebuild_tables.py --scale quick
    python scripts/rebuild_tables.py --scale reduced
    python scripts/rebuild_tables.py --scale reduced --only table

The full paper scale (K=250, T=200, 1000 training episodes, 30 test episodes,
11 schemes) is ``--scale full``; it needs many hours on CPU.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import numpy as np  # noqa: E402

from dt_ha_dpso.config import DEFAULT_CONFIG  # noqa: E402
from dt_ha_dpso.experiments import (  # noqa: E402
    render_fig, render_table3, render_table4, run_sweep, run_tables,
    scale_cfg, write_dat, write_results,
)

SCALES: dict[str, dict] = {
    "quick": dict(n_uav=4, n_ue=40, slots=6, train_episodes=2,
                  eval_episodes=2, sweep_slots=4, sweep_train=1,
                  sweep_eval=1),
    "reduced": dict(n_uav=4, n_ue=120, slots=16, train_episodes=6,
                    eval_episodes=4, sweep_slots=8, sweep_train=2,
                    sweep_eval=2),
    "full": dict(n_uav=4, n_ue=250, slots=200, train_episodes=1000,
                 eval_episodes=30, sweep_slots=200, sweep_train=1000,
                 sweep_eval=30),
}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--scale", choices=tuple(SCALES), default="quick")
    ap.add_argument("--only", choices=("table", "fig3", "fig4", "fig5", "all"),
                    default="all")
    ap.add_argument("--eval-seed", type=int, default=90_000)
    ap.add_argument("--out", type=str, default=None)
    args = ap.parse_args()

    meta = dict(SCALES[args.scale])
    meta["eval_seed"] = args.eval_seed
    meta["scale"] = args.scale
    meta["tau_trans_ms"] = (DEFAULT_CONFIG.sdn.tau_trans_s * 1e3)

    scale_dir = args.out or str(ROOT / "runs" / "repro" / args.scale)
    out = pathlib.Path(scale_dir)
    out.mkdir(parents=True, exist_ok=True)

    from dt_ha_dpso.sim_inputs import apply_to_config, load_overrides
    _base = apply_to_config(DEFAULT_CONFIG, load_overrides())
    cfg = scale_cfg(_base, meta["n_uav"], meta["n_ue"], meta["slots"])
    payload: dict = {"meta": meta, "tables": {}, "figures": {}}

    if args.only in ("table", "all", "fig3"):
        rows = run_tables(cfg, meta, out, log=lambda m: print(m, flush=True))
        payload["tables"]["rows"] = rows
        (out / "table3.tex").write_text(render_table3(rows, meta),
                                        encoding="utf-8")
        (out / "table4.tex").write_text(render_table4(rows, meta),
                                        encoding="utf-8")

        # Fig. 3: training convergence of the first three table variants.
        conv = [r for r in rows if r["variant"] in
                ("proposed", "wo_cf_feudal", "madqn")][:3]
        with (out / "fig3.dat").open("w", encoding="utf-8") as fh:
            for r in conv:
                hist = r["train_history"]["rate_gbps"]
                xs = np.arange(1, len(hist) + 1)
                fh.write(f"# {r['label']}\n")
                for x, y in zip(xs, hist):
                    fh.write(f"{int(x)} {y:.4f}\n")
                fh.write("\n")
        (out / "fig3.tex").write_text(
            "\n".join(f"% {r['label']}: see fig3.dat" for r in conv) + "\n",
            encoding="utf-8")

    if args.only in ("fig4", "all"):
        curves = run_sweep(cfg, meta, "uav", log=lambda m: print(m, flush=True))
        payload["figures"]["uav"] = curves
        for key, c in curves.items():
            write_dat(out / f"fig4_{key}.dat", c["x"], c["y"], c["yerr"],
                      [c["label"]])
        (out / "fig4.tex").write_text(
            render_fig(curves, "Number of UAVs ($U$)",
                       "Sum-rate versus swarm size"), encoding="utf-8")

    if args.only in ("fig5", "all"):
        curves = run_sweep(cfg, meta, "users", log=lambda m: print(m, flush=True))
        payload["figures"]["users"] = curves
        for key, c in curves.items():
            write_dat(out / f"fig5_{key}.dat", c["x"], c["y"], c["yerr"],
                      [c["label"]])
        (out / "fig5.tex").write_text(
            render_fig(curves, "Number of ground users ($K$)",
                       "Sum-rate versus user density"), encoding="utf-8")

    write_results(out, payload)
    print(json.dumps({k: (v if not isinstance(v, list) else len(v))
                      for k, v in meta.items()}, indent=2))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
