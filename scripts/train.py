"""Train the Feudal Counterfactual MARL + DT-HA-DPSO framework.

Usage:
    python scripts/train.py --episodes 20 --uav 4 --ue 60
"""

from __future__ import annotations

import argparse
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from dataclasses import replace  # noqa: E402

import numpy as np  # noqa: E402

from dt_ha_dpso.config import DEFAULT_CONFIG  # noqa: E402
from dt_ha_dpso.marl.trainer import FeudalTrainer  # noqa: E402


def build_config(args) -> "object":
    cfg = DEFAULT_CONFIG
    cfg = replace(cfg, physical=replace(cfg.physical, n_uav=args.uav,
                                         n_ue=args.ue, slots=args.slots))
    return cfg


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--episodes", type=int, default=20)
    ap.add_argument("--uav", type=int, default=4)
    ap.add_argument("--ue", type=int, default=60)
    ap.add_argument("--slots", type=int, default=40)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--no-warm-start", action="store_true")
    ap.add_argument("--out", type=str, default="runs/train")
    args = ap.parse_args()

    cfg = build_config(args)
    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    trainer = FeudalTrainer(cfg, seed=args.seed, warm_start=not args.no_warm_start)
    history = trainer.train(episodes=args.episodes, log=print)
    trainer.save(str(out / "checkpoint.pt"))

    np.savez(out / "history.npz", **{k: np.asarray(v) for k, v in history.items()})
    summary = {k: float(v[-1]) for k, v in history.items()
               if v and np.isfinite(float(v[-1]))}
    (out / "summary.json").write_text(json.dumps(summary, indent=2))
    print(f"saved checkpoint and history to {out}")


if __name__ == "__main__":
    main()
