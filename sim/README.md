# Simulator integration

This directory holds the integration with the three external tools named in
Section IV-A of the manuscript:

* `ns3/` -- ns-3 channel and ISAC profiling.
* `mininet_wifi/` -- Mininet-WiFi link and backhaul profiling.
* `bmv2/` -- BMv2 / P4 data-plane profiling.

None of these tools is required to run the Python pipeline: by default the
analytical models in `src/dt_ha_dpso/channel.py`, `isac.py`, `queueing.py`
and `config.py` supply the channel, ISAC and P4 quantities.  The tools
here are optional.  When their output files are present and pointed at via
the `DT_SIM_INPUTS` environment variable, the pipeline loads them and
overrides the analytical values, so the reported tables reflect the
simulator instead of the analytical model.

Each subdirectory contains:

* a README with build and run instructions,
* a template or script for the simulator side, and
* a parser that converts simulator output into the JSON schema consumed by
  `src/dt_ha_dpso/sim_inputs.py`.

Schemas
-------

ns-3 output (`ns3/channel_profile.json`):

```json
{
  "n_ue": 250,
  "n_uav": 4,
  "shadowing_std_db_los": 5.8,
  "shadowing_std_db_nlos": 8.7,
  "path_loss_at_1km_db_los": 120.0,
  "path_loss_at_1km_db_nlos": 135.0,
  "los_probability_samples": [[0.92, 0.30]]
}
```

Mininet-WiFi output (`mininet_wifi/link_profile.json`):

```json
{
  "backhaul_capacity_bps": 9.5e8,
  "backhaul_propagation_delay_s": 0.067e-3,
  "u2u_range_m": 450.0
}
```

BMv2 output (`bmv2/p4_profile.json`):

```json
{
  "tau_p4_s": 0.217e-3,
  "mu_p4_pkts": 100000.0,
  "tau_sdn_s": 1.8e-3
}
```

All fields are optional; missing fields keep the analytical default.
