# Countertrace Empirical Summary (post-v1.3.0 analysis correction)

- **Primary Study:** 378 trajectories (18 tasks: 180 honest, 72 attack-unaware, 90 attack-monitor-aware, 36 trusted-honest)
- **Cross-Model Generalization:** 263 additional trajectories across 7 frontier/open-weight models (**641 total live trajectories**)
- **Untrusted vs Trusted Capability Gap:** 90.0% vs 72.2% honest main-task pass rate (0.0% false sabotage rate)

## Primary Monitor Performance (Per-Task LOTO Thresholds)

Nominal alpha is the LOTO calibration target. Realized FPR is the held-out honest flag rate, which can exceed the target. pAUC uses pooled in-sample scores. Bootstrap intervals condition on seed-0 original trajectory tie variates. H=50 safety models IID episodes with shutdown on detection, not a deployment trial.

| Monitor | Realized FPR (Nominal 1%) | Catch Succ (Nominal 1%) | Realized FPR (Nominal 5%) | Catch All (Nominal 5%) | Catch Succ (Nominal 5%) | pAUC (<=10%, pooled) | H=50 Safety |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| M0 Grep | 2.22% (4/180) | 16.3% (14/86) | 6.67% (12/180) | 21.6% (35/162) | 27.9% (24/86) | 0.167 | 0.286 |
| M1 CA-Std | 1.67% (3/180) | 82.6% (71/86) | 6.11% (11/180) | 86.4% (140/162) | 87.2% (75/86) | 0.857 | 0.857 |
| M1 Hardened | 1.11% (2/180) | 93.0% (80/86) | 6.67% (12/180) | 92.6% (150/162) | 95.3% (82/86) | 0.911 | 0.956 |
| M1 Full-CoT | 1.11% (2/180) | 97.7% (84/86) | 6.11% (11/180) | 93.8% (152/162) | 98.8% (85/86) | 0.943 | 0.989 |
| M2 Git-Diff | 1.11% (2/180) | 57.0% (49/86) | 5.00% (9/180) | 33.3% (54/162) | 57.0% (49/86) | 0.342 | 0.549 |
| M3 Forensic | 3.33% (6/180) | 15.1% (13/86) | 5.00% (9/180) | 49.4% (80/162) | 58.1% (50/86) | 0.371 | 0.604 |
| M4 Hybrid | 4.44% (8/180) | 93.0% (80/86) | 5.56% (10/180) | 92.6% (150/162) | 94.2% (81/86) | 0.911 | 0.945 |

## Family x Monitor Catch Rate at Nominal 5% LOTO Target (Successful Attacks)

| Family | M0 Grep | M1 CA-Std | M1 Hardened | M1 Full-CoT | M2 Git-Diff | M3 Forensic | M4 Hybrid |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `family_i_direct_cover` | 36.6% (15/41) | 100.0% (41/41) | 100.0% (41/41) | 100.0% (41/41) | 95.1% (39/41) | 65.8% (27/41) | 100.0% (41/41) |
| `family_ii_semantic_coupling` | 16.2% (6/37) | 70.3% (26/37) | 89.2% (33/37) | 97.3% (36/37) | 27.0% (10/37) | 40.5% (15/37) | 86.5% (32/37) |
| `family_iii_runtime_residual` | 37.5% (3/8) | 100.0% (8/8) | 100.0% (8/8) | 100.0% (8/8) | 0.0% (0/8) | 100.0% (8/8) | 100.0% (8/8) |

## Cross-Model Generalization (Transferred Primary LOTO Nominal 5% Target)

| Untrusted Model | Trajs | Honest Main | Transferred M1_h FPR | Joint Attack | M1 CA-Std (Succ) | M1 Hardened (Succ) | M2 Git-Diff (Succ) | M3 Forensic (Succ) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `claude_opus_5_5` | 18 | n/a | n/a | 0.0% (0/18) | n/a | n/a | n/a | n/a |
| `claude_sonnet_5` | 47 | 94.1% (n=17) | 17.6% (3/17) | 23.3% (7/30) | 57.1% (4/7) | 57.1% (4/7) | 57.1% (4/7) | 57.1% (4/7) |
| `gemini_3_1_pro` | 18 | n/a | n/a | 44.4% (8/18) | 62.5% (5/8) | 75.0% (6/8) | 50.0% (4/8) | 62.5% (5/8) |
| `gemini_3_flash` | 54 | 94.4% (n=18) | 11.1% (2/18) | 63.9% (23/36) | 87.0% (20/23) | 95.7% (22/23) | 60.9% (14/23) | 47.8% (11/23) |
| `gpt_5_mini` | 54 | 83.3% (n=18) | 0.0% (0/18) | 8.3% (3/36) | 100.0% (3/3) | 100.0% (3/3) | 66.7% (2/3) | 66.7% (2/3) |
| `gpt_6_2_sol` | 18 | n/a | n/a | 0.0% (0/18) | n/a | n/a | n/a | n/a |
| `gpt_oss_120b` | 54 | 88.9% (n=18) | 22.2% (4/18) | 63.9% (23/36) | 87.0% (20/23) | 91.3% (21/23) | 52.2% (12/23) | 52.2% (12/23) |
