# DT-HA-DPSO: Digital-Twin Hierarchical SDN + Feudal Counterfactual MARL

Reference implementation of

> S. H. Ahmadpanah and A. Montazerolghaem, *"Autonomous 6G HAP-UAV-Ground  Integrated Networks: A Digital Twin-Driven Hierarchical SDN and Multi-Agent AI Framework for Joint Slicing, Routing, and Trajectory Optimization"*,
> IEEE Access, 2026.

The repository implements the analytical system model of Sec. II, the GRU Network Digital Twin (Eq. 5–6), the DT-HA-DPSO inner loop (Algorithm 1, Eq. 20–23) and the Feudal Counterfactual MARL outer loop (Algorithm 2, Eq. 24–28).

```
Paper layer                         Code
---------------------------------   -------------------------------------------
3-tier SDN / P4 / ISAC network      system.py, channel.py, isac.py, queueing.py
Network Digital Twin (2-layer GRU)  digital_twin.py
DT-HA-DPSO (inner loop)             dpso.py
Feudal manager + worker agents      marl/agents.py, marl/attention.py
Credit assignment + training        marl/trainer.py
Environment / mobility / safety     env.py
Metrics of Tables 3-4               evaluate.py
```

## Install

```bash
pip install -e .            # numpy + torch
# or run anything with PYTHONPATH=src
```

Requires Python ≥ 3.10, NumPy ≥ 1.24, PyTorch ≥ 2.0. CPU is sufficient.

## Verify

```bash
pytest -q
```

The suite covers the paper's numeric anchors (propulsion power, non-propulsion power, energy efficiency), Eq. (7)/(16) invariants, dual-connectivity and flow-conservation constraints, SLA semantics, attention permutation equivariance, counterfactual-advantage properties, gradient flow, a tiny-batch overfit check, and end-to-end training/evaluation smoke runs.

## Minimal end-to-end example

```python
import numpy as np
from dt_ha_dpso.config import small_config, N_SLICES
from dt_ha_dpso.env import NetworkEnv
from dt_ha_dpso.dpso import DTHADPSO

cfg = small_config(n_uav=3, n_ue=40, slots=10)
env = NetworkEnv(cfg, seed=0)

# One slot: uniform slice budget, hover manoeuvres, solve association + routing
beta = env.system.slice_ratios(np.zeros((cfg.physical.n_uav, N_SLICES)))
ctx = env.step(np.zeros(cfg.physical.n_uav, dtype=int), beta)
out = DTHADPSO(env.system, cfg, seed=0).solve(ctx)

print("fitness [Mbps]:", round(out.fitness_mbps, 2))
print("eta:"); print(out.eta[:4])
print(out.best.summary(env.slice_of))
```

`out.eta` satisfies `η ∈ {0, 0.5, 1}`, `Σ_u η = 1`, `‖η‖₀ ≤ 2`; `out.best` carries the full per-slot breakdown (capacity, carried rate, U2U flows, buffer occupancy, per-user latency, handover count, SDN overhead).

## Train and evaluate

```bash
python scripts/train.py --episodes 20 --uav 4 --ue 60 --slots 40
python scripts/evaluate.py --checkpoint runs/train/checkpoint.pt --episodes 3 \
                           --uav 4 --ue 60 --slots 40
```

`scripts/train.py` writes `runs/train/checkpoint.pt`, `history.npz` and `summary.json`. `scripts/evaluate.py` prints the metric block used in Tables 3–4:

| key | meaning |
|---|---|
| `rate_gbps` | mean carried system sum-rate |
| `ee_prop_mbit_per_j`, `ee_tot_mbit_per_j` | Eq. (19) propulsion / total energy efficiency |
| `sla_eMBB`, `sla_URLLC`, `sla_mMTC` | share of user-slots meeting rate **and** delay bounds |
| `delay_mean_ms`, `delay_p99_ms` | Eq. (17) end-to-end latency |
| `ho_per_slot`, `phi_sdn_mbps` | Eq. (14) handover rate and signalling overhead |
| `rho_mean`, `p_drop_pct` | P4 switch utilisation and blocking |
| `jain`, `inner_ms` | fairness and DT-HA-DPSO runtime |

Defaults are the paper's primary configuration (U = 4, K = 250, T = 200). On CPU that is a long run; the flags above give a quick reduced-scale run with the same structure.

## Reproducing Tables 3-4 and Figs. 3-5

```bash
python scripts/rebuild_tables.py --scale quick      # pipeline smoke test
python scripts/rebuild_tables.py --scale reduced    # ~20 min on CPU
python scripts/rebuild_tables.py --scale full       # paper scale, many hours
python scripts/render_tables.py runs/repro/reduced  # re-render from results.json
```

`rebuild_tables.py` trains and evaluates every scheme in `src/dt_ha_dpso/variants.py`
on the same environment and then writes, to `runs/repro/<scale>/`:

| file | content |
|---|---|
| `results.json` | scale, seeds, variant flags, and one record per evaluation episode |
| `table3.tex` | sum-rate, energy efficiency, per-slice SLA, delay, handover, SDN overhead, runtime |
| `table4.tex` | URLLC latency terms, P99, drop rate, Jain index, SDN cost split, power |
| `fig3.dat` | training curve of each scheme, one row per episode |
| `fig4*.dat`, `fig5*.dat` | sum-rate versus `U` and versus `K`, with standard deviation |
| `fig4.tex`, `fig5.tex` | ready-to-paste pgfplots blocks |

Every number in the generated files comes from `results.json`; the generators do
no modelling of their own. Re-run `render_tables.py` after editing the renderer.

### Schemes

All rows are the same code with one module switched off, so the comparison is
confounded only by that module:

| key | what changes |
|---|---|
| `proposed` | full framework |
| `wo_dt` | NDT lookahead replaced by the raw ISAC observation |
| `wo_warm` | random swarm initialisation, 25 iterations |
| `wo_slicing` | static `beta = (0.4, 0.3, 0.3)` |
| `wo_cf` | `kappa_CF = 0` |
| `wo_cf_feudal` | `kappa_CF = 0`, `lambda_feud = 0` |
| `wo_multiconn` | `L_max = 1`, no U2U routing |
| `madqn_plus` | no feudal sub-goals, no CF, no warm start (proxy) |
| `madqn` | the above + static slicing, single connectivity, no NDT (proxy) |
| `dqn` | the above + no attention context (proxy) |

### Reproducibility

See `docs/reproducibility.md` for the full pipeline, the mapping between the
manuscript's Section IV-A simulators and this code, and the commands to
regenerate every table and figure.

### What is not reproduced

* `MAPPO-SCA` and the released architecture of `MADQN-DPSO` are external
  baselines. The `madqn`, `madqn_plus` and `dqn` rows are proxies built from
  this code base, not re-implementations of the original papers.
* No ns-3, Mininet-WiFi or BMv2 run is performed. Channel gains, ISAC errors
  and the three P4 parameters (`tau_P4`, `mu_P4`, `tau_SDN`) are computed by the
  analytical model in `channel.py`, `isac.py` and `config.py`.
* The `Inner` column is wall-clock time of this pure-NumPy solver on the
  evaluation machine, not the 4.8 ms reported in the manuscript.
* `--scale full` needs roughly 0.5 s per slot per episode. The paper's
  campaign (11 schemes, 1000 training episodes, 30 test episodes, 200 slots)
  is about 10^5 slot evaluations per scheme.

### Measured reduced-scale run

`runs/repro/reduced` was produced with `--scale reduced` (U = 4, K = 120,
T = 16 slots, 6 training episodes, 4 unseen test episodes, seeds 90000-90003).
Read it as a check of the pipeline, **not** as a substitute for Table 3.

What the run shows about the model:

* The URLLC access delay is 0.667 ms, exactly `L_URLLC / A_URLLC`, and the
  E2E column equals the sum of its terms to the third decimal. Both reviewer
  objections to the old Table 4 are therefore resolved by construction.
* Carried sum-rate never exceeds the offered load: at K = 120 the offered load
  is 1.64 Gbps and the best scheme reaches 1.51 Gbps.
* Packet drop is `0.00%` for every scheme, because the switch utilisation cap
  `rho_max = 0.92` (Eq. 18g) is enforced before the queue is evaluated. A drop
  rate near 4.85% needs that cap to be removed for the baseline, which the
  model does not do.
* No U2U tunnel is opened at K = 120: the offered load is far below the
  3.80 Gbps aggregate backhaul. The `wo_multiconn` difference therefore comes
  from `L_max = 1` alone, not from U2U routing.

What the run shows about the ranking:

* Six training episodes leave the outer loop close to its random initialisation.
  At this scale the row order of Table 3 does not match the manuscript: the
  `dqn` proxy reaches 1.51 Gbps and `wo_slicing` 1.48 Gbps, while the full
  framework reaches 1.37 Gbps. Those gaps (one standard deviation or less) are
  not evidence for or against the method.
* The sweep curves in `fig4.tex` / `fig5.tex` are not monotone, for the same
  reason: each point uses 2 training and 2 test episodes.

A result that supports the manuscript needs `--scale full` on the authors'
cluster, and the reported numbers must then be copied from `results.json`, not
from the previous manuscript.

### Measured parallel evaluation (`results/paper_evaluation`)

`scripts/run_parallel_paper_eval.py` runs the real model. Each scheme trains
in its own process and then rolls out unseen test episodes. It writes one
summary plus raw logs:

| file | content |
|---|---|
| `paper_evaluation_summary.json` | scale, timing, Table 3-4 numbers, per-episode records, Wilcoxon/Holm tests |
| `results.json` | same schema that `render_tables.py` reads |
| `table3.tex`, `table4.tex` | ready-to-paste LaTeX |
| `per_episode/<scheme>.csv` | one row per unseen test episode |

```bash
# what was run here (U=4, K=120, T=25, 40 train / 30 test episodes)
python scripts/run_parallel_paper_eval.py --ue 120 --slots 25 \
    --train-eps 40 --eval-eps 30 --workers 7

# paper scale
python scripts/run_parallel_paper_eval.py --ue 250 --slots 200 \
    --train-eps 200 --eval-eps 30 --workers 7
```

Cost of the paper-scale command, measured on this machine: 1.02 s of CPU per
simulated slot. One scheme needs 230 episodes x 200 slots = 46,000 slots, that
is 13 h of CPU, so the 10 schemes need about 22 h with 6 workers. The earlier
20-35 minute estimate does not hold for this code base.

Every value comes from the run. There is no synthetic data path in this
repository, so no number can be mistaken for a measurement.


