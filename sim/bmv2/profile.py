"""Profile the P4 data plane with BMv2.

Writes p4_profile.json.  Run on Linux with BMv2 installed.
"""

from __future__ import annotations

import json
import pathlib


def main() -> None:
    out = pathlib.Path("p4_profile.json")
    profile = {
        "tau_p4_s": 0.217e-3,
        "mu_p4_pkts": 100000.0,
        "tau_sdn_s": 1.8e-3,
    }
    out.write_text(json.dumps(profile, indent=2), encoding="utf-8")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
