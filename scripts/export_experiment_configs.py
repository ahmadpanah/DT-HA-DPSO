"""Export the experiment scale definitions and ablation variant flags.

Writes (relative to the project root):

  configs/experiments.json   one entry per reported scale (quick, reduced,
                             full, paper_evaluation) with every parameter.
  configs/variants.json      one entry per scheme with its ablation flags.

No simulation is performed.
"""

from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from dt_ha_dpso.config import DEFAULT_CONFIG  # noqa: E402
# Scale definitions mirror scripts/rebuild_tables.py::SCALES.
SCALES = {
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
from dt_ha_dpso.variants import TABLE_VARIANTS, VARIANT_INDEX  # noqa: E402
from dataclasses import asdict  # noqa: E402


def main() -> None:
    out = ROOT / "configs"
    out.mkdir(exist_ok=True)

    experiments = {}
    for name, meta in SCALES.items():
        m = dict(meta)
        m["eval_seed"] = 90_000
        m["tau_trans_ms"] = DEFAULT_CONFIG.sdn.tau_trans_s * 1e3
        experiments[name] = m
    # paper_evaluation scale (matches run_parallel_paper_eval defaults)
    experiments["paper_evaluation"] = {
        "n_uav": 4,
        "n_ue": 250,
        "slots": 200,
        "train_episodes": 200,
        "eval_episodes": 30,
        "eval_seed": 90_000,
        "workers": 6,
        "tau_trans_ms": DEFAULT_CONFIG.sdn.tau_trans_s * 1e3,
        "note": "Run with scripts/run_parallel_paper_eval.py (defaults).",
    }
    (out / "experiments.json").write_text(
        json.dumps(experiments, indent=2), encoding="utf-8")

    variants = {}
    for v in TABLE_VARIANTS:
        variants[v.key] = {
            "label": v.label,
            "flags": asdict(v),
        }
    # sweep variants are a subset; record all known variants
    for key, v in VARIANT_INDEX.items():
        if key not in variants:
            variants[key] = {"label": v.label, "flags": asdict(v)}
    (out / "variants.json").write_text(
        json.dumps(variants, indent=2), encoding="utf-8")
    print(f"wrote {out / 'experiments.json'} and {out / 'variants.json'}")


if __name__ == "__main__":
    main()