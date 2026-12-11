# ns-3 integration

Builds a small ns-3 script that reproduces the 3D urban channel of
Sec. II-B and exports the parameters the Python model consumes.

## Prerequisites

* ns-3 (tested with 3.40+) on Linux.
* Python 3.10+.

## Build and run

```bash
cd sim/ns3
# copy the template into an ns-3 scratch directory, then
# ./ns3 run "scratch/channel_profile --nUe=250 --nUav=4 --out=channel_profile.json"
python parse_ns3.py channel_profile.json
```

The parser writes `channel_profile.json` in the schema documented in
`sim/README.md`.  Point the Python pipeline at it with:

```bash
export DT_SIM_INPUTS=/path/to/sim_outputs
python scripts/rebuild_tables.py --scale reduced
```

## Files

* `channel_profile.cc` -- ns-3 template (propagation + shadowing).
* `parse_ns3.py` -- converts ns-3 output to the JSON schema.
