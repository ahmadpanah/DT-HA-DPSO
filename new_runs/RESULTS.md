# Follow-up experiments — measured results (13 Dec 2026)

Code: `ahmadpanah/DT-HA-DPSO`, commit `7ace2f0`, plus the patch in
`files/repo-fixes/experiment-switches.patch` (adds `--only`,
`--hotspot-frac/--hotspot-radius`, `--mix-phases`, the `proposed_vmax` variant
and the `force_vmax` mask in `env.py`).

Machine: 2 CPU cores, PyTorch 2.15.0+cpu, NumPy (venv), 2 workers.
Setup of every campaign: U = 4, T = 25 slots, M = 100 training episodes,
N = 30 unseen test episodes on seeds 90000–90029, greedy evaluation.

| campaign | command output dir | wall clock | ms per simulated slot |
|---|---|---|---|
| 1. equal airspeed, K = 120 | `vmax_check` | 971 s | 298 |
| 2. hotspot, K = 250 | `hotspot_250` | 1290 s | 395 |
| 3. non-stationary, K = 120 | `nonstationary_120` | 973 s | 296 |
| 4. U2U probe, K = 700, T = 15, M = 60, N = 20 | `u2u_probe_700` | 1360 s | 1133 |

## 1. Equal airspeed (K = 120, stationary demand)

| scheme | rate (Gbps) | EE_prop (Mb/J) | EE_tot (Mb/J) | URLLC SLA | eMBB SLA | delay (ms) | HO (/slot) | Phi_SDN (Mbps) | P_prop (W) |
|---|---|---|---|---|---|---|---|---|---|
| Proposed (free speed) | 1.439 ± 0.026 | 1.694 | 1.349 | 99.82% | 57.36% | 2.98 | 1.44 | 2.2 | 849.6 |
| Proposed @ V_max | 1.413 ± 0.030 | 1.663 | 1.325 | 99.22% | 48.87% | 3.03 | 4.31 | 6.5 | 849.6 |

Paired Wilcoxon (Holm): rate p = 1.4e-3, d = 0.71; URLLC SLA p = 1.4e-3;
mean latency p = 2.3e-7.

Reading: the constraint removes hovering, but this retrain already flies at
V_max, so P_prop is 849.6 W in both rows and the airspeed contribution is
zero. The archived campaign (Table IV) gave P_prop = 689.8 W and
EE_prop = 2.07 Mb/J from a policy that hovered in about 91% of its UAV-slots.
Training is not seeded, so the energy margin is policy-dependent: report both
1.69 and 2.07 Mb/J, or the range.

## 2. Dense hotspot with U2U available (K = 250, 95% of UEs in a 25 m disk)

| scheme | rate (Gbps) | EE_prop | URLLC SLA | eMBB SLA | delay (ms) | HO (/slot) | Phi_SDN (Mbps) | P_prop (W) | N_U2U |
|---|---|---|---|---|---|---|---|---|---|
| Proposed (L_max = 2) | 1.556 ± 0.201 | 1.831 | 92.25% | 0.31% | 4.03 | 36.5 | 54.8 | 849.6 | 0 |
| w/o Multi-Conn (L_max = 1) | 1.482 ± 0.338 | 1.766 | 85.57% | 0.54% | 4.70 | 56.7 | 85.0 | 839.2 | 0 |

Paired Wilcoxon (Holm): latency p = 5.1e-3; HO and Phi_SDN p = 1.2e-6;
rate p = 0.79 (tied).

Reading: multi-connectivity helps latency, overhead and handovers, but no U2U
tunnel opens in any of the 30 episodes.

## 3. Non-stationary demand (K = 120, mix 0.60/0.25/0.15 → 0.20/0.35/0.45 at mid-episode)

| scheme | rate (Gbps) | EE_prop | URLLC SLA | eMBB SLA | delay (ms) | HO (/slot) | Phi_SDN (Mbps) | P_prop (W) |
|---|---|---|---|---|---|---|---|---|
| Proposed (adaptive slicing) | 1.259 ± 0.018 | 1.536 | 99.88% | 34.39% | 3.30 | 4.48 | 6.7 | 819.7 |
| w/o Dynamic Slicing (static) | 1.069 ± 0.036 | 1.258 | 89.06% | 21.32% | 3.75 | 12.96 | 19.4 | 849.6 |

Paired Wilcoxon (Holm): all nine metrics p ≤ 1.7e-5; rate p = 2e-8, d = 7.96.

Reading: +17.8% carried rate for adaptive slicing. This is the setting in which
slicing wins on rate, so the stationary tie of Table III is a property of
stationary demand.

## 4. U2U activation probe (K = 700, all UEs in a 20 m disk, T = 15, M = 60, N = 20)

Rate 1.538 ± 0.168 Gbps, URLLC SLA 39.55%, rho_mean = 0.827, N_U2U = 0 in
20/20 episodes, queueing delay unbounded (system saturated).

Reading: the mechanism stays idle even under saturation. Static capacity check:
one UAV serving all 250 UEs reaches ~1.02 Gbps carried access against the
0.95 Gbps backhaul cap, so the overflow margin is at most 7%, and the learned
association keeps the per-UAV load below the cap. To exercise U2U, lower the
per-UAV backhaul.

## What is still not measured

* U2U overflow with a reduced per-UAV backhaul (the only way it activates).
* Campaign at M ≥ 500.
* Physical P4/SmartNIC deployment; external baselines (MAPPO-SCA).

## Files

`files/new_runs/<campaign>/` holds the full summary JSON (per-episode records,
Wilcoxon/Holm tables, timing) and `per_episode/<scheme>.csv` for every run, so
each number above can be re-derived without re-simulating.
