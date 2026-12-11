"""Re-render Tables 3-4 and Figs. 3-5 from a saved results.json.

Use this after editing the renderer; it never re-runs a simulation.

    python scripts/render_tables.py runs/repro/reduced
"""

from __future__ import annotations

import argparse
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from dt_ha_dpso.experiments import (  # noqa: E402
    render_fig, render_table3, render_table4, write_dat,
)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir", type=str)
    args = ap.parse_args()

    out = pathlib.Path(args.run_dir)
    payload = json.loads((out / "results.json").read_text(encoding="utf-8"))
    meta = payload["meta"]
    meta.setdefault("tau_trans_ms", 1.6)

    rows = payload.get("tables", {}).get("rows", [])
    if rows:
        (out / "table3.tex").write_text(render_table3(rows, meta),
                                        encoding="utf-8")
        (out / "table4.tex").write_text(render_table4(rows, meta),
                                        encoding="utf-8")

    for tag, xlabel, title in (("uav", "Number of UAVs ($U$)",
                                "Sum-rate versus swarm size"),
                               ("users", "Number of ground users ($K$)",
                                "Sum-rate versus user density")):
        curves = payload.get("figures", {}).get(tag)
        if not curves:
            continue
        fig = "fig4" if tag == "uav" else "fig5"
        for key, c in curves.items():
            write_dat(out / f"{fig}_{key}.dat", c["x"], c["y"], c["yerr"],
                      [c["label"]])
        (out / f"{fig}.tex").write_text(render_fig(curves, xlabel, title),
                                        encoding="utf-8")
    print(f"re-rendered {out}")


if __name__ == "__main__":
    main()
