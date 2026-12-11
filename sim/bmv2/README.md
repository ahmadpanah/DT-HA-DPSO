# BMv2 / P4 integration

Profiles the P4 data plane (match-action traversal time, service rate, flow
table installation time) using BMv2 (simple_switch).

## Prerequisites

* BMv2 (simple_switch) and p4c.
* Python 3.10+ with thrift.

## Run

```bash
p4c-bm2-ss sim/bmv2/switch.p4 -o sim/bmv2/switch.json
sudo simple_switch -i 0@eth0 sim/bmv2/switch.json
python sim/bmv2/profile.py --out p4_profile.json
```

The script writes `p4_profile.json` in the schema documented in
`sim/README.md`.
