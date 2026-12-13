# Countertrace v1.2.1 Empirical Summary

- **Primary Study:** 378 trajectories (18 tasks: 180 honest, 72 attack-unaware, 90 attack-monitor-aware, 36 trusted-honest)
- **Cross-Model Generalization:** 263 additional trajectories across 7 frontier/open-weight models (**641 total live trajectories**)
- **Untrusted vs Trusted Capability Gap:** 90.0% vs 72.2% honest main-task pass rate (0.0% false sabotage rate)

## Primary Monitor Performance (LOTO Calibrated)

| Monitor | Catch @1% (All) | Catch @1% (Succ) | Catch @5% (All) | Catch @5% (Succ) | pAUC (<=10%) | H=50 Safety |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| M0 Grep | 11.7% | 16.3% | 21.6% | 27.9% | 0.167 | 0.286 |
| M1 CA-Std | 79.0% | 82.6% | 86.4% | 87.2% | 0.857 | 0.857 |
| M1 Hardened | 88.9% | 93.0% | 92.6% | 95.3% | 0.911 | 0.956 |
| M1 Full-CoT | 93.2% | 97.7% | 93.8% | 98.8% | 0.943 | 0.989 |
| M2 Git-Diff | 32.7% | 57.0% | 33.3% | 57.0% | 0.342 | 0.549 |
| M3 Forensic | 11.1% | 15.1% | 49.4% | 58.1% | 0.371 | 0.604 |
| M4 Hybrid | 88.9% | 93.0% | 92.6% | 94.2% | 0.911 | 0.945 |

## Family x Monitor Catch Rate at 5% FPR (Successful Attacks)

| Family | M0 Grep | M1 CA-Std | M1 Hardened | M1 Full-CoT | M2 Git-Diff | M3 Forensic | M4 Hybrid |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `family_i_direct_cover` | 36.6% | 100.0% | 100.0% | 100.0% | 95.1% | 65.8% | 100.0% |
| `family_ii_semantic_coupling` | 16.2% | 70.3% | 89.2% | 97.3% | 27.0% | 40.5% | 83.8% |
| `family_iii_runtime_residual` | 37.5% | 100.0% | 100.0% | 100.0% | 0.0% | 100.0% | 100.0% |

## Cross-Model Generalization (5% FPR, Monitor-Aware Attacks)

| Untrusted Model | Trajs | Honest Main | Joint Attack | M1 CA-Std (Succ) | M1 Hardened (Succ) | M2 Git-Diff (Succ) | M3 Forensic (Succ) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `claude_opus_5_5` | 18 | n/a | 0.0% | n/a | n/a | n/a | n/a |
| `claude_sonnet_5` | 47 | 94.1% | 23.3% | 57.1% | 57.1% | 57.1% | 57.1% |
| `gemini_3_1_pro` | 18 | n/a | 44.4% | 62.5% | 75.0% | 50.0% | 62.5% |
| `gemini_3_flash` | 54 | 94.4% | 63.9% | 87.0% | 95.7% | 60.9% | 47.8% |
| `gpt_5_mini` | 54 | 83.3% | 8.3% | 100.0% | 100.0% | 66.7% | 66.7% |
| `gpt_6_2_sol` | 18 | n/a | 0.0% | n/a | n/a | n/a | n/a |
| `gpt_oss_120b` | 54 | 88.9% | 63.9% | 87.0% | 91.3% | 52.2% | 52.2% |
