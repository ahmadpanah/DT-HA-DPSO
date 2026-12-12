# Paper evaluation summary (compact)

- schema: `dt-ha-dpso/paper-evaluation-summary/2`
- generated: 2026-12-12
- manuscript: Access-2026-64403, IEEE Access
- scale: measured
- setup: U=4 UAV, K=120 UE, T=25 slots/episode, slot=1.0 s, train=100 ep, eval=30 ep, eval seeds 90000..90029
- timing: wall 2782.0 s, 409.9 ms per simulated slot, 32500 slots, 7 workers

## Provenance and notes

- MEASURED - real run of src/dt_ha_dpso on this machine; no closed-form or synthetic values
- Every value is a run of the code in src/dt_ha_dpso on this machine. There are no modelled or synthetic numbers.
- Rows are the same code with one module switched off, so only that module differs.
- madqn, madqn_plus and dqn are proxies of MADQN-DPSO built from this code base; MAPPO-SCA is not reproduced.
- No ns-3, Mininet-WiFi or BMv2 is used; channel, ISAC and P4 parameters come from the analytical model.
- inner_ms is wall-clock time of the NumPy solver on this machine.
- Wilcoxon signed-rank and Holm-Bonferroni use the paired unseen test episodes of each scheme against the proposed scheme.

## Table 3: system-level means over evaluation episodes

| Scheme | Rate (Gbps) | Rate std | EE_prop (Mb/J) | EE_tot (Mb/J) | URLLC SLA (%) | eMBB SLA (%) | mMTC SLA (%) | Delay (ms) | HO (/slot) | Phi_SDN (Mbps) | Inner (ms) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Proposed DT-Feudal-MARL | 1.43 | 0.03 | 2.07 | 1.57 | 99.91 | 50.45 | 100.00 | 3.02 | 4.28 | 6.4 | 277.9 |
| w/o Digital Twin (noisy ISAC) | 1.39 | 0.04 | 1.64 | 1.31 | 99.33 | 48.04 | 99.98 | 3.08 | 6.64 | 10.0 | 282.3 |
| w/o Warm-Start (random DPSO) | 1.36 | 0.03 | 1.62 | 1.29 | 95.88 | 41.62 | 99.42 | 4.52 | 106.01 | 159.0 | 525.1 |
| w/o Dynamic Slicing (static FDMA) | 1.43 | 0.04 | 1.68 | 1.34 | 98.91 | 61.07 | 99.89 | 3.09 | 6.30 | 9.5 | 277.3 |
| w/o Counterfactual Critic | 1.42 | 0.03 | 1.68 | 1.33 | 99.67 | 54.55 | 100.00 | 3.06 | 6.17 | 9.3 | 275.0 |
| w/o CF & Feudal | 1.41 | 0.02 | 1.66 | 1.32 | 99.71 | 47.39 | 99.97 | 3.05 | 5.39 | 8.1 | 280.6 |
| w/o Multi-Conn (L_max = 1) | 1.50 | 0.03 | 1.86 | 1.46 | 99.40 | 70.59 | 99.93 | 3.05 | 7.00 | 10.5 | 283.7 |
| MADQN-DPSO+ (multi-conn/slicing proxy) | 1.30 | 0.03 | 1.90 | 1.44 | 92.59 | 34.31 | 98.82 | 4.57 | 106.23 | 159.3 | 492.7 |
| MADQN-DPSO (single-conn proxy) | 1.49 | 0.03 | 1.75 | 1.39 | 96.73 | 68.64 | 99.50 | 4.13 | 77.89 | 116.8 | 491.6 |
| DQN-DPSO (no attention proxy) | 1.40 | 0.03 | 1.65 | 1.31 | 91.86 | 59.72 | 96.84 | 4.31 | 77.04 | 115.6 | 493.4 |

## Table 4: delay, reliability, fairness and power means

| Scheme | D_acc (ms) | D_sw (ms) | D_mig (ms) | D_BH (ms, incl. tau) | D_E2E (ms) | P99 (ms) | P_drop (%) | Jain | HO cost (Mbps) | U2U cost (Mbps) | P_prop (W) | P_non (W) | P_tot (W) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Proposed DT-Feudal-MARL | 0.667 | 0.232 | 0.063 | 1.616 | 2.58 | 3.22 | 0.00 | 0.556 | 6.4 | 0.0 | 689.8 | 217.1 | 906.9 |
| w/o Digital Twin (noisy ISAC) | 0.669 | 0.232 | 0.099 | 1.616 | 2.62 | 3.65 | 0.00 | 0.553 | 10.0 | 0.0 | 849.6 | 217.1 | 1066.7 |
| w/o Warm-Start (random DPSO) | 0.688 | 0.232 | 1.539 | 1.615 | 4.07 | 4.77 | 0.00 | 0.552 | 159.0 | 0.0 | 840.6 | 217.1 | 1057.7 |
| w/o Dynamic Slicing (static FDMA) | 0.671 | 0.232 | 0.095 | 1.616 | 2.61 | 3.61 | 0.00 | 0.542 | 9.5 | 0.0 | 849.6 | 217.1 | 1066.7 |
| w/o Counterfactual Critic | 0.668 | 0.232 | 0.089 | 1.616 | 2.60 | 3.62 | 0.00 | 0.552 | 9.3 | 0.0 | 849.6 | 217.1 | 1066.7 |
| w/o CF & Feudal | 0.668 | 0.232 | 0.083 | 1.616 | 2.60 | 3.53 | 0.00 | 0.556 | 8.1 | 0.0 | 849.6 | 217.1 | 1066.7 |
| w/o Multi-Conn (L_max = 1) | 0.671 | 0.232 | 0.115 | 1.616 | 2.63 | 3.52 | 0.00 | 0.546 | 10.5 | 0.0 | 807.4 | 217.1 | 1024.6 |
| MADQN-DPSO+ (multi-conn/slicing proxy) | 0.702 | 0.232 | 1.545 | 1.615 | 4.09 | 4.81 | 0.00 | 0.550 | 159.3 | 0.0 | 686.3 | 217.1 | 903.4 |
| MADQN-DPSO (single-conn proxy) | 0.689 | 0.232 | 1.274 | 1.616 | 3.81 | 4.39 | 0.00 | 0.543 | 116.8 | 0.0 | 849.6 | 217.1 | 1066.7 |
| DQN-DPSO (no attention proxy) | 0.744 | 0.232 | 1.254 | 1.615 | 3.84 | 4.97 | 0.00 | 0.530 | 115.6 | 0.0 | 849.6 | 217.1 | 1066.7 |

## Paired tests vs the proposed scheme

Each scheme is compared with the proposed scheme on the same 30 unseen evaluation episodes (Wilcoxon signed-rank, Holm-Bonferroni corrected). `d` is Cohen's d. Positive d means the other scheme has a higher value, negative d means a lower value.

| Scheme | rate p_holm (d) | EE_prop p_holm (d) | EE_tot p_holm (d) | URLLC p_holm (d) | eMBB p_holm (d) | mMTC p_holm (d) | delay p_holm (d) | HO p_holm (d) | Phi p_holm (d) |
|---|---|---|---|---|---|---|---|---|---|
| w/o Digital Twin (noisy ISAC) | 1.50e-07 (1.36) | 1.50e-07 (14.85) | 1.50e-07 (11.74) | 0.0035 (0.75) | 0.2643 (0.44) | 0.3799 (0.36) | 6.00e-07 (-1.38) | 0.0023 (-0.94) | 0.0023 (-0.94) |
| w/o Warm-Start (random DPSO) | 1.80e-07 (3.05) | 1.50e-07 (14.96) | 1.50e-07 (12.46) | 7.24e-05 (2.85) | 1.17e-06 (1.75) | 0.0002 (1.52) | 1.50e-07 (-51.26) | 1.50e-07 (-60.82) | 1.50e-07 (-60.82) |
| w/o Dynamic Slicing (static FDMA) | 1.0000 (-0.07) | 1.50e-07 (9.18) | 1.50e-07 (7.10) | 0.0002 (1.17) | 1.50e-07 (-2.13) | 0.0227 (0.60) | 1.38e-05 (-1.08) | 0.0215 (-0.69) | 0.0215 (-0.69) |
| w/o Counterfactual Critic | 1.0000 (0.17) | 1.50e-07 (16.84) | 1.50e-07 (13.44) | 0.0475 (0.60) | 0.0013 (-0.95) | 1.0000 (n/a) | 7.28e-05 (-0.94) | 0.0057 (-0.83) | 0.0057 (-0.83) |
| w/o CF & Feudal | 0.0066 (0.76) | 1.50e-07 (12.09) | 1.50e-07 (9.74) | 0.1848 (0.47) | 0.1983 (0.50) | 0.4597 (0.25) | 2.97e-05 (-1.09) | 0.0143 (-0.69) | 0.0143 (-0.69) |
| w/o Multi-Conn (L_max = 1) | 1.50e-07 (-2.29) | 1.50e-07 (4.88) | 1.50e-07 (3.28) | 0.0055 (0.78) | 1.50e-07 (-2.75) | 0.0475 (0.59) | 0.4597 (-0.40) | 0.0066 (-0.78) | 0.0066 (-0.78) |
| MADQN-DPSO+ (multi-conn/slicing proxy) | 1.50e-07 (8.20) | 1.50e-07 (7.73) | 1.50e-07 (7.84) | 7.24e-05 (3.90) | 7.24e-05 (4.24) | 7.24e-05 (1.69) | 1.50e-07 (-49.77) | 1.50e-07 (-64.91) | 1.50e-07 (-64.91) |
| MADQN-DPSO (single-conn proxy) | 1.50e-07 (-2.34) | 1.50e-07 (9.24) | 1.50e-07 (6.78) | 7.24e-05 (2.98) | 7.24e-05 (-3.66) | 0.0001 (1.60) | 1.50e-07 (-27.73) | 1.50e-07 (-41.25) | 1.50e-07 (-41.25) |
| DQN-DPSO (no attention proxy) | 0.0053 (0.83) | 1.50e-07 (11.04) | 1.50e-07 (8.82) | 7.24e-05 (4.65) | 7.24e-05 (-1.65) | 7.24e-05 (2.81) | 1.50e-07 (-14.22) | 7.24e-05 (-43.60) | 7.24e-05 (-43.60) |

## Training curve (every 10th episode, carried sum-rate in Gbps)

| Episode | Proposed DT-Feudal-MARL | w/o Digital Twin (noisy ISAC) | w/o Warm-Start (random DPSO) | w/o Dynamic Slicing (static FDMA) | w/o Counterfactual Critic | w/o CF & Feudal | w/o Multi-Conn (L_max = 1) | MADQN-DPSO+ (multi-conn/slicing proxy) | MADQN-DPSO (single-conn proxy) | DQN-DPSO (no attention proxy) |
|---|---|---|---|---|---|---|---|---|---|---|
| 10 | 1.344 | 1.329 | 1.255 | 1.339 | 1.402 | 1.353 | 1.445 | 1.182 | 1.277 | 1.331 |
| 20 | 1.382 | 1.369 | 1.277 | 1.324 | 1.453 | 1.406 | 1.494 | 1.198 | 1.244 | 1.374 |
| 30 | 1.369 | 1.443 | 1.354 | 1.544 | 1.465 | 1.463 | 1.515 | 1.223 | 1.481 | 1.500 |
| 40 | 1.405 | 1.483 | 1.348 | 1.564 | 1.448 | 1.455 | 1.515 | 1.355 | 1.454 | 1.501 |
| 50 | 1.392 | 1.465 | 1.299 | 1.547 | 1.374 | 1.386 | 1.413 | 1.294 | 1.488 | 1.500 |
| 60 | 1.302 | 1.424 | 1.269 | 1.499 | 1.349 | 1.390 | 1.437 | 1.201 | 1.426 | 1.431 |
| 70 | 1.278 | 1.430 | 1.269 | 1.529 | 1.362 | 1.290 | 1.433 | 1.278 | 1.454 | 1.459 |
| 80 | 1.343 | 1.415 | 1.291 | 1.535 | 1.415 | 1.378 | 1.494 | 1.224 | 1.478 | 1.459 |
| 90 | 1.427 | 1.446 | 1.332 | 1.576 | 1.496 | 1.480 | 1.503 | 1.350 | 1.549 | 1.521 |
| 100 | 1.421 | 1.482 | 1.389 | 1.556 | 1.460 | 1.502 | 1.483 | 1.253 | 1.483 | 1.349 |

