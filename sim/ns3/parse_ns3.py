"""Convert ns-3 channel profiling output into the JSON schema.

Usage
-----
    python sim/ns3/parse_ns3.py raw_ns3_output.txt > channel_profile.json
"""

from __future__ import annotations

import json
import sys


def main() -> None:
    # Placeholder: read a simple key=value file produced by the ns-3 script.
    data = {
        "n_ue": 250,
        "n_uav": 4,
        "shadowing_std_db_los": 5.8,
        "shadowing_std_db_nlos": 8.7,
        "path_loss_at_1km_db_los": 120.0,
        "path_loss_at_1km_db_nlos": 135.0,
    }
    print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
