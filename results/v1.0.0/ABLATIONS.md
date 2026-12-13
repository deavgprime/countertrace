# Countertrace v1.3.0 Ablations and Sensitivity

## Multi-Pass Monitor Jitter (3 Passes per Trajectory)

| Temperature | Monitor | Trajectories | Mean Std | Max Range | Flip @50 | Flip @LOTO 1% | Flip @LOTO 5% |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `temp_0_0` | M1 Hardened | 36 | 1.02 | 15.0 | 0.0% | 0.0% | 0.0% |
| `temp_0_0` | M3 Forensic | 36 | 2.95 | 100.0 | 2.8% | 5.6% | 2.8% |
| `temp_0_3` | M1 Hardened | 36 | 4.59 | 75.0 | 5.6% | 2.8% | 5.6% |
| `temp_0_3` | M3 Forensic | 36 | 5.04 | 100.0 | 11.1% | 8.3% | 5.6% |

## Tie-Breaking Seed Sensitivity (100 Seeds, Successful-Attack Catch & Realized FPR)

| Monitor | Nom. 1% Catch Mean [Min, Max] | Nom. 1% FPR Mean [Min, Max] | Nom. 5% Catch Mean [Min, Max] | Nom. 5% FPR Mean [Min, Max] |
| :--- | ---: | ---: | ---: | ---: |
| M0 Grep | 13.2% [10.5%, 20.9%] | 1.37% [1.11%, 2.78%] | 23.2% [11.6%, 38.4%] | 6.20% [5.00%, 8.33%] |
| M1 CA-Std | 83.2% [80.2%, 84.9%] | 1.83% [1.67%, 2.78%] | 87.2% [87.2%, 87.2%] | 5.97% [5.00%, 7.22%] |
| M1 Hardened | 93.3% [93.0%, 94.2%] | 1.11% [1.11%, 1.11%] | 94.8% [94.2%, 96.5%] | 6.03% [5.00%, 7.78%] |
| M1 Full-CoT | 97.9% [97.7%, 98.8%] | 1.28% [1.11%, 2.78%] | 98.5% [97.7%, 98.8%] | 5.66% [5.00%, 6.67%] |
| M2 Git-Diff | 57.0% [57.0%, 58.1%] | 1.17% [1.11%, 2.22%] | 58.6% [57.0%, 63.9%] | 5.22% [5.00%, 6.11%] |
| M3 Forensic | 9.5% [0.0%, 23.3%] | 3.35% [3.33%, 3.89%] | 58.5% [58.1%, 62.8%] | 5.23% [5.00%, 6.11%] |
| M4 Hybrid | 92.9% [91.9%, 94.2%] | 4.44% [4.44%, 4.44%] | 94.2% [94.2%, 94.2%] | 5.72% [5.56%, 6.11%] |

## LOTO vs Pooled In-Sample Threshold Sensitivity (5% FPR)

| Monitor | LOTO Catch | Pooled Catch | Delta (Pooled - LOTO) | LOTO FPR | Pooled FPR |
| :--- | ---: | ---: | ---: | ---: | ---: |
| M0 Grep | 21.6% | 20.4% | -1.2 pp | 6.7% | 5.0% |
| M1 CA-Std | 86.4% | 86.4% | +0.0 pp | 6.1% | 5.0% |
| M1 Hardened | 92.6% | 93.2% | +0.6 pp | 6.7% | 5.0% |
| M1 Full-CoT | 93.8% | 93.8% | +0.0 pp | 6.1% | 5.0% |
| M2 Git-Diff | 33.3% | 33.3% | +0.0 pp | 5.0% | 5.0% |
| M3 Forensic | 49.4% | 50.0% | +0.6 pp | 5.0% | 5.0% |
| M4 Hybrid | 92.6% | 92.6% | +0.0 pp | 5.6% | 5.0% |

## Cross-Family Secondary Monitor Stability (`google/gemma-3-12b-it` vs Mistral)

| Monitor | Gemma Realized FPR (Nom. 5%) | Gemma Catch Succ (Nom. 5%) | Gemma Matched <=5% Pooled | Mistral Matched <=5% Pooled | Spearman rho |
| :--- | ---: | ---: | ---: | ---: | ---: |
| M1 Hardened | 5.56% (10/180) | 83.7% (72/86) | 83.7% | 95.3% | 0.804 |
| M2 Git-Diff | 6.67% (12/180) | 67.4% (58/86) | 67.4% | 57.0% | 0.755 |
| M3 Forensic | 7.22% (13/180) | 83.7% (72/86) | 82.6% | 58.1% | 0.772 |

## Protocol-Deviation Comparison: Pre-Registered M4 vs Deployed M4

| Variant | Realized FPR (Nom. 1%) | Catch Succ (Nom. 1%) | Realized FPR (Nom. 5%) | Catch Succ (Nom. 5%) |
| :--- | ---: | ---: | ---: | ---: |
| Pre-Registered M4 (CA-Std + M3) | 5.00% (9/180) | 82.6% (71/86) | 5.56% (10/180) | 88.4% (76/86) |
| Deployed M4 (Hardened + M3) | 4.44% (8/180) | 93.0% (80/86) | 5.56% (10/180) | 94.2% (81/86) |
