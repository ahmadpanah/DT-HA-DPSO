"""Export Gauss-Markov mobility traces for a given seed and scale.

The UE mobility model is the Gauss-Markov process of Sec. II-A
(``env._move_ues``, ``gm_alpha`` in ``config.py``); UAV positions follow the
hover manoeuvre.  Output: two CSV files

  <out>/ue_trace.csv   columns: slot, ue, x, y, z
  <out>/uav_trace.csv  columns: slot, uav, x, y, z

Usage
-----
    python scripts/export_mobility_traces.py --ue 120 --slots 25 --seed 0 \\
        --out traces/gm_seed0
"""

from __future__ import annotations

import argparse
import csv
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import numpy as np  # noqa: E402

from dt_ha_dpso.config import DEFAULT_CONFIG  # noqa: E402
from dt_ha_dpso.env import NetworkEnv  # noqa: E402
from dataclasses import replace as dreplace  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ue", type=int, default=120)
    ap.add_argument("--slots", type=int, default=25)
    ap.add_argument("--uav", type=int, default=4)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", type=pathlib.Path, required=True)
    args = ap.parse_args()

    cfg = DEFAULT_CONFIG
    phys = dreplace(cfg.physical, n_ue=args.ue, n_uav=args.uav, slots=args.slots)
    cfg = dreplace(cfg, physical=phys)

    env = NetworkEnv(cfg, seed=args.seed)
    out = args.out
    out.mkdir(parents=True, exist_ok=True)

    beta = env.system.slice_ratios(np.zeros((cfg.physical.n_uav, 3)))

    with (out / "ue_trace.csv").open("w", newline="", encoding="utf-8") as f_ue, \
         (out / "uav_trace.csv").open("w", newline="", encoding="utf-8") as f_uav:
        w_ue = csv.writer(f_ue)
        w_uav = csv.writer(f_uav)
        w_ue.writerow(["slot", "ue", "x", "y", "z"])
        w_uav.writerow(["slot", "uav", "x", "y", "z"])
        for slot in range(cfg.physical.slots):
            for u in range(cfg.physical.n_uav):
                p = env.uav_pos[u]
                w_uav.writerow([slot, u, float(p[0]), float(p[1]), float(p[2])])
            for k in range(cfg.physical.n_ue):
                p = env.ue_pos[k]
                w_ue.writerow([slot, k, float(p[0]), float(p[1]), float(p[2])])
            actions = np.zeros(cfg.physical.n_uav, dtype=int)
            env.step(actions, beta)
            env.realize(np.full((cfg.physical.n_ue, cfg.physical.n_uav),
                                1.0 / cfg.physical.n_uav))
    print(f"wrote traces to {out}")


if __name__ == "__main__":
    main()