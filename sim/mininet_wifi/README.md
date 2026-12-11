# Mininet-WiFi integration

Profiles the wireless backhaul and U2U links so the Python pipeline can use
measured link capacities and propagation delays instead of the analytical
values in `config.py`.

## Prerequisites

* Linux with Mininet-WiFi installed.
* Python 3.10+.

## Run

```bash
sudo python sim/mininet_wifi/profile.py --out link_profile.json
```

The script writes `link_profile.json` in the schema documented in
`sim/README.md`.

## Files

* `profile.py` -- Mininet-WiFi profiling script.
