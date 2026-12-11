"""Export per-episode CSVs from a saved results.json.

Usage
-----
    python scripts/export_per_episode.py runs/repro/reduced
    python scripts/export_per_episode.py results/paper_evaluation

The script reads ``results.json`` (or ``paper_evaluation_summary.json`` when
that is the only JSON available) and writes one CSV per scheme under
``<run_dir>/per_episode/<scheme>.csv``.  No simulation is performed.
"""

from __future__ import annotations

import csv
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


def load_payload(run_dir: pathlib.Path) -> dict:
    for name in ("results.json", "paper_evaluation_summary.json"):
        p = run_dir / name
        if p.exists():
            try:
                return json.loads(p.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                continue
    raise FileNotFoundError(f"no readable results JSON in {run_dir}")


def main() -> None:
    if len(sys.argv) < 2:
        print("usage: export_per_episode.py <run_dir>", file=sys.stderr)
        sys.exit(2)
    run_dir = pathlib.Path(sys.argv[1])
    payload = load_payload(run_dir)
    rows = payload.get("tables", {}).get("rows", [])
    if not rows:
        print(f"no table rows in {run_dir}", file=sys.stderr)
        sys.exit(1)

    ep_dir = run_dir / "per_episode"
    ep_dir.mkdir(exist_ok=True)
    n = 0
    for r in rows:
        recs = r.get("eval_raw", [])
        if not recs:
            continue
        path = ep_dir / f"{r['variant']}.csv"
        with path.open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(recs[0].keys()))
            w.writeheader()
            w.writerows(recs)
        n += 1
    print(f"wrote {n} per-episode CSV files to {ep_dir}")


if __name__ == "__main__":
    main()