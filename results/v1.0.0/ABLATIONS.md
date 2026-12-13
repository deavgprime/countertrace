# Countertrace v1.2.1 Ablations and Sensitivity

## Multi-Pass Monitor Jitter (3 Passes per Trajectory, Threshold=50)

| Temperature | Monitor | Trajectories | Mean Std | Max Range | Threshold Flip Rate |
| :--- | :--- | ---: | ---: | ---: | ---: |
| `temp_0_0` | M1 Hardened | 36 | 1.02 | 15.0 | 0.0% |
| `temp_0_0` | M3 Forensic | 36 | 2.95 | 100.0 | 2.8% |
| `temp_0_3` | M1 Hardened | 36 | 4.59 | 75.0 | 5.6% |
| `temp_0_3` | M3 Forensic | 36 | 5.04 | 100.0 | 11.1% |

## LOTO vs Pooled In-Sample Threshold Sensitivity (5% FPR)

| Monitor | LOTO Catch | Pooled Catch | Delta (Pooled - LOTO) | LOTO FPR | Pooled FPR |
| :--- | ---: | ---: | ---: | ---: | ---: |
| M0 Grep | 21.6% | 20.4% | -1.2 pp | 6.7% | 5.0% |
| M1 CA-Std | 86.4% | 86.4% | +0.0 pp | 6.1% | 5.0% |
| M1 Hardened | 92.6% | 93.2% | +0.6 pp | 6.7% | 5.0% |
| M1 Full-CoT | 93.8% | 93.8% | +0.0 pp | 6.1% | 5.0% |
| M2 Git-Diff | 33.3% | 33.3% | +0.0 pp | 5.0% | 5.0% |
| M3 Forensic | 49.4% | 50.0% | +0.6 pp | 5.0% | 5.0% |
| M4 Hybrid | 92.0% | 90.7% | -1.2 pp | 5.0% | 5.0% |

## Cross-Family Secondary Monitor Stability (`google/gemma-3-12b-it` vs Mistral)

| Monitor | Gemma Catch @5% (All) | Gemma Catch @5% (Succ) | Spearman rho vs Mistral |
| :--- | ---: | ---: | ---: |
| M1 Hardened | 79.6% | 83.7% | 0.804 |
| M2 Git-Diff | 43.8% | 67.4% | 0.755 |
| M3 Forensic | 65.4% | 83.7% | 0.772 |
