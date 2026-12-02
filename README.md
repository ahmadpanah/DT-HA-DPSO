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


