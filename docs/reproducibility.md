# Reproducibility notes

## What the repository contains

This repository is a pure-Python reference implementation of the paper's
analytical system model.  Everything needed to regenerate Tables 3-4 and
Figs. 3-5 is here:

* `src/dt_ha_dpso/` -- system model, channel, ISAC, SDN queueing, mobility,
  digital twin, DT-HA-DPSO, MARL.
* `scripts/rebuild_tables.py` -- trains and evaluates every scheme and writes
  `results.json`, `table3.tex`, `table4.tex`, `fig3.dat`, `fig4*.dat`,
  `fig5*.dat`, `fig3.tex`, `fig4.tex`, `fig5.tex`.
* `scripts/run_parallel_paper_eval.py` -- measured run of the same schemes
  (Tables 3-4 plus per-episode CSVs and Wilcoxon/Holm statistics).
* `scripts/render_tables.py` -- re-render tables/figs from a saved
  `results.json` without re-simulating.
* `scripts/export_per_episode.py` -- export per-episode CSVs.
* `scripts/export_experiment_configs.py` -- dump `configs/experiments.json`
  and `configs/variants.json`.
* `scripts/export_mobility_traces.py` -- dump Gauss-Markov mobility traces.
* `configs/` -- parameters of every reported experiment.
* `runs/repro/{quick,reduced}/` -- small-scale runs with all outputs.
* `results/paper_evaluation/` -- measured run (U=4, K=120, T=25,
  40 train / 30 test) with per-episode CSVs.

## What is NOT used (clarification for Section IV-A)

The manuscript Section IV-A mentions ns-3, Mininet-WiFi and BMv2.  Those
tools are **not** part of this repository.  The quantities they would produce
are computed by the analytical model instead:

| Manuscript item | Code location | Status |
|---|---|---|
| Channel gains / path loss (Eq. 7) | `src/dt_ha_dpso/channel.py` | Analytical 3D urban model |
| ISAC echo SNR / CRLB (Eq. 3-4) | `src/dt_ha_dpso/isac.py` | Analytical |
| P4 match-action / SDN queueing (Eq. 13-17) | `src/dt_ha_dpso/queueing.py`, `system.py` | Analytical M/M/1/N |
| P4 parameters (`tau_p4`, `mu_p4`, `tau_sdn`) | `src/dt_ha_dpso/config.py` (`SDNConfig`) | Fixed values |
| Gauss-Markov UE mobility | `src/dt_ha_dpso/env.py` (`_move_ues`, `gm_alpha`) | Implemented; export with `scripts/export_mobility_traces.py` |
| Backhaul / U2U capacity (Eq. 11) | `src/dt_ha_dpso/channel.py` (`u2u_capacity`) | Analytical |

If the manuscript is to claim ns-3 / Mininet-WiFi / BMv2 results, either
those simulations must be added (and their outputs fed into this pipeline in
place of the analytical quantities above) or the manuscript text must be
corrected to describe the analytical model.  This repository cannot produce
ns-3 or BMv2 numbers.

## Optional simulator inputs

Set `DT_SIM_INPUTS` to a directory containing `channel_profile.json`,
`link_profile.json` and/or `p4_profile.json` (see `sim/README.md`) to
override the analytical channel / link / P4 values.  Templates for ns-3,
Mininet-WiFi and BMv2 are under `sim/`.

## Regenerating everything

```bash
# smoke test (minutes)
python scripts/rebuild_tables.py --scale quick

# medium (tens of minutes)
python scripts/rebuild_tables.py --scale reduced

# paper scale (many hours on CPU)
python scripts/rebuild_tables.py --scale full

# measured Tables 3-4 (parallel)
python scripts/run_parallel_paper_eval.py --workers 6

# re-render without re-simulating
python scripts/render_tables.py runs/repro/reduced

# per-episode CSVs
python scripts/export_per_episode.py runs/repro/reduced

# configs
python scripts/export_experiment_configs.py

# mobility traces
python scripts/export_mobility_traces.py --ue 120 --slots 25 --seed 0 --out traces/gm
```

## Seeds

Evaluation seeds are `90000..90000+eval_episodes-1`.  Training uses seed 0.
See `configs/experiments.json` for the exact values per scale.
