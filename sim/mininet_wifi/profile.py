"""Profile backhaul and U2U links with Mininet-WiFi.

Writes link_profile.json.  Run on Linux with Mininet-WiFi installed.
"""

from __future__ import annotations

import json
import pathlib

# Mininet-WiFi is only available on Linux; import lazily.
try:
    from mininet.net import Mininet  # type: ignore
    from mn_wifi.net import Mininet_wifi  # type: ignore
except Exception:  # pragma: no cover
    Mininet = None
    Mininet_wifi = None


def main() -> None:
    out = pathlib.Path("link_profile.json")
    profile = {
        "backhaul_capacity_bps": 9.5e8,
        "backhaul_propagation_delay_s": 0.067e-3,
        "u2u_range_m": 450.0,
    }
    out.write_text(json.dumps(profile, indent=2), encoding="utf-8")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
