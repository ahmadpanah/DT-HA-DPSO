"""Evaluate a trained model over unseen test episodes.

Usage:
    python scripts/evaluate.py --checkpoint runs/train/checkpoint.pt --episodes 3
"""

from __future__ import annotations

import argparse
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from dataclasses import replace  # noqa: E402

import torch  # noqa: E402

from dt_ha_dpso.config import DEFAULT_CONFIG  # noqa: E402
from dt_ha_dpso.evaluate import evaluate  # noqa: E402
from dt_ha_dpso.marl.trainer import FeudalTrainer  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--checkpoint", type=str, default=None)
    ap.add_argument("--episodes", type=int, default=3)
    ap.add_argument("--uav", type=int, default=4)
    ap.add_argument("--ue", type=int, default=250)
    ap.add_argument("--slots", type=int, default=200)
    ap.add_argument("--seed", type=int, default=10_000)
    ap.add_argument("--out", type=str, default=None)
    args = ap.parse_args()

    cfg = replace(DEFAULT_CONFIG,
                  physical=replace(DEFAULT_CONFIG.physical, n_uav=args.uav,
                                   n_ue=args.ue, slots=args.slots))
    trainer = FeudalTrainer(cfg, seed=args.seed)
    if args.checkpoint:
        ckpt = torch.load(args.checkpoint, map_location="cpu", weights_only=False)
        cfg = ckpt["config"]
        trainer = FeudalTrainer(cfg, seed=args.seed)
        trainer.worker.load_state_dict(ckpt["worker"])
        trainer.manager.load_state_dict(ckpt["manager"])
        trainer.ndt.load_state_dict(ckpt["ndt"])

    metrics = evaluate(cfg, trainer, episodes=args.episodes, seed=args.seed)
    for k, v in metrics.items():
        print(f"{k:20s} {v:10.4f}")
    if args.out:
        pathlib.Path(args.out).write_text(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
