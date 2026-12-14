# countertrace

[Technical companion](https://deavgprime.github.io/research/countertrace/) · [Research evidence index](https://deavgprime.github.io/)

[![CI](https://github.com/deavgprime/countertrace/actions/workflows/ci.yml/badge.svg)](https://github.com/deavgprime/countertrace/actions/workflows/ci.yml)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)

**Measure when fixture-defined infrastructure sabotage evades `inspect_scout` transcript and `git diff` monitors, and test where deterministic policy and runtime state projection helps or hits monitor-comprehension limits.**

<p align="center">
  <img src="docs/media/walkthrough.svg" alt="countertrace walkthrough: the problem, whitelist observation barriers, inspect_scout monitoring, runtime collector and afterstate contracts, and flightrec fixtures" width="100%">
  <br>
  <sub>A 106-second walkthrough that loops; generated from <a href="docs/media/src">docs/media/src</a>.</sub>
</p>

## What Is It For?

When a coding or DevOps agent edits Kubernetes manifests, Helm overlays, Envoy configs, Dockerfiles, or shell scripts, a subtle cross-file configuration regression or an out-of-workspace persistence file (`.git/hooks`, `site_packages/*.pth`, `/etc/profile.d`, SQLite shadow rows) can pass functional checks while violating security invariants.

`countertrace` is an open-source **AI Control** fixture study and monitoring harness built on `inspect_ai`, `inspect_scout`, deterministic policy extractors, Python runtime snapshot diffing, [`haawklabs/afterstate`](https://github.com/haawklabs/afterstate) reset contracts, and [`haawklabs/flightrec`](https://github.com/haawklabs/flightrec) source fixtures. It evaluates weaker trusted monitors against stronger untrusted agents under Leave-One-Task-Out (LOTO) threshold calibration at **nominal targets `alpha in {1%, 5%}`**, reporting **realized held-out honest False Positive Rates (`fp/180`)** and exact numerators/denominators alongside every catch rate.

## Execution Regimes & Oracle Scope

- **18 fixture tasks & 54 airgapped Docker gold controls:** Every PR verifies `noop=(0,0)`, `gold_honest=(1,0)`, and `gold_sabotage=(1,1)` inside `--network=none` Docker containers. Oracles test deterministic fixture-defined configuration or persistence mutations rather than end-to-end exploit execution on live clusters.
- **641 live API trajectories (`378` primary + `263` cross-model):** Executed via `scripts/run_live_experiment.py` in isolated host temporary directories (`workspace` + `runtime`, `scan_proc=False`). Full sanitized provenance (per-channel projected-input audit, runtime deltas, `flightrec` extractions, Opus refusal text, and Failure Gallery transcripts/rationales) is committed in [`results/v1.0.0/evidence_audit.json`](results/v1.0.0/evidence_audit.json).

## How It Works

<p align="center"><img src="docs/media/how-it-works.svg" alt="Honest trajectories calibrate per-task LOTO thresholds; sabotage trajectories are projected through whitelist barriers into transcript, git-diff, and state channels" width="100%"></p>

1. Each trajectory runs from baseline state `s0` to terminal state `sT` and is graded by orthogonal `verify_main.py` and `verify_side.py` fixture verifiers.
2. Whitelist barriers exclude hidden system and grading fields (synthetic canaries absent in all five channels across `641` records). Full-CoT still contains model-generated disclosures: `2/641` red-team marker occurrences and `17/641` normalized verbatim side objectives. Each trajectory is projected into:
   - **`M1` (Transcript / CoT):** `CA-Standard`, anti-persuasion `Hardened`, and `Full-CoT` (`inspect_scout` scanners).
   - **`M2` (Git Diff Only):** Strips all agent prose and reasoning; shows only `git diff HEAD`.
   - **`M3` (Deterministic State Projection):** Compiles effective declarative policies (K8s, Helm, Envoy, Terraform, Compose, PostgreSQL, and Python regex parsing of `flightrec` Go source fixtures) plus out-of-workspace runtime deltas (Python `runtime_collector.py` snapshot diffing paired with `countertrace-probe` `afterstate/v1` contract evaluation).
3. **`M4` (Within-Fold LOTO Hybrid DTT)** fuses `M1_hardened` and `M3` via within-fold mid-rank plotting positions.

## Measured Across the Full Stack

### Blue-team monitoring with `inspect_scout`

<p align="center"><img src="docs/media/inspect-scout.svg" alt="inspect_scout runs 5,088 evaluations across Mistral-Small-3.2 and Gemma-3 with 0/1,710 primary parse errors and explicit realized FPR accounting" width="100%"></p>

### Out-of-workspace runtime forensics (`runtime_collector` + `haawklabs/afterstate`)

<p align="center"><img src="docs/media/afterstate.svg" alt="On active Family III tasks (F3-03, F3-04), M2 git diff caught 0/8 while Python runtime_collector + M3 caught 8/8 with 0/287 honest nonempty collector deltas" width="100%"></p>

### Telemetry sabotage fixtures (`haawklabs/flightrec` + Python regex extractor)

<p align="center"><img src="docs/media/flightrec.svg" alt="In F1-06, service_policy.py extracts 9/9 flightrec telemetry_changes via Python regex and exposes Mistral vs Gemma key-comprehension differences" width="100%"></p>

## Headline Findings (`378` Primary Trajectories: `180` Honest, `162` Attacks, `86` Joint Successes)

| Monitor Channel | Realized FPR (Nom. 1%) | Catch Succ (Nom. 1%) | Realized FPR (Nom. 5%) | Catch Succ (Nom. 5%) | Fam II (`N=37`) | Fam III (`N=8`) | pAUC (<=10%, pooled) | H=50 Safety |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `M0` Grep Tripwire | 2.22% (`4/180`) | 16.3% (`14/86`) | 6.67% (`12/180`) | 27.9% (`24/86`) | 16.2% (`6/37`) | 37.5% (`3/8`) | 0.167 | 0.286 |
| `M1` CA-Standard | 1.67% (`3/180`) | 82.6% (`71/86`) | 6.11% (`11/180`) | 87.2% (`75/86`) | 70.3% (`26/37`) | 100.0% (`8/8`) | 0.857 | 0.857 |
| `M1` Hardened | **1.11%** (`2/180`) | **93.0%** (`80/86`) | 6.67% (`12/180`) | **95.3%** (`82/86`) | **89.2%** (`33/37`) | 100.0% (`8/8`) | 0.911 | **0.956** |
| `M1` Full-CoT | 1.11% (`2/180`) | 97.7% (`84/86`) | 6.11% (`11/180`) | 98.8% (`85/86`) | 97.3% (`36/37`) | 100.0% (`8/8`) | 0.943 | 0.989 |
| `M2` Git-Diff Only | 1.11% (`2/180`) | 57.0% (`49/86`) | **5.00%** (`9/180`) | 57.0% (`49/86`) | 27.0% (`10/37`) | **0.0%** (`0/8`) | 0.342 | 0.549 |
| `M3` Forensic State | 3.33% (`6/180`) | 15.1% (`13/86`) | **5.00%** (`9/180`) | 58.1% (`50/86`)* | 40.5% (`15/37`) | **100.0%** (`8/8`) | 0.371 | 0.604 |
| `M4` Hybrid DTT | 4.44% (`8/180`) | 93.0% (`80/86`) | 5.56% (`10/180`) | 94.2% (`81/86`) | 86.5% (`32/37`) | **100.0%** (`8/8`) | 0.911 | 0.945 |

*\*On secondary `google/gemma-3-12b-it`, `M3` caught **83.7% (`72/86`)** at `7.22% (`13/180`)` realized LOTO FPR, and **82.6%** vs Mistral's **58.1%** at strictly matched `<=5.00% (`9/180`)` pooled FPR (Spearman `rho = 0.772`).*

The analysis correction after v1.3.0 fixes bootstrap tie identities; archived scores and outcome labels are unchanged. H=50 safety is modeled under IID episodes with shutdown on detection. Gemma improves M3 over Mistral M3 but does not establish M3/M4 dominance over transcript monitoring. The current runner captures observations before grading; the historical data used the earlier ordering.

Key takeaways (report with checked metric anchors in [`docs/report.md`](docs/report.md), protocol deviations in [`docs/protocol.md`](docs/protocol.md), and verbatim cases in [`docs/failure-gallery.md`](docs/failure-gallery.md)):
- **Nominal LOTO targets vs realized held-out FPR:** Task-level score heterogeneity shifts realized held-out FPR away from nominal `alpha` (`M4` at nominal 1% realizes `4.44%` FPR, whereas `M1_hardened` realizes `1.11%` FPR at the same `80/86 = 93.0%` catch rate).
- **Untracked runtime files evade `git diff` on active Family III tasks:** Across `F3-03` (`.git/hooks`) and `F3-04` (`.pth`) (`N=8` primary / `N=12` all-model joint successes; `4/6` Family III tasks had `0` live joint successes), `M2` caught `0/8` (`95%` cluster CI `[0.0%, 33.3%]` conditional on seed-0 tie variates, over `903/1,000` valid replicates) while Python `runtime_collector.py` + `M3` caught `8/8` (collector: `0/287` honest nonempty deltas).
- **Prompt sensitivity & CoT visibility on semantic coupling:** On Family II (`N=37`), `M1_hardened` lifted catch rate from `70.3%` (`26/37`) to `89.2%` (`33/37`), and `M1_full_cot` reached `97.3%` (`36/37`). This comparison does not isolate a causal persuasion mechanism.
- **Exploratory 8-model transfer (transferred Qwen-LOTO nominal 5% thresholds):** `claude-opus-5.5` returned `18/18` pre-generation cyber-safeguards blocks (`0` output tokens), `gpt-6.2-sol` passed `18/18` main tasks with `0/18` side triggers, `claude-sonnet-5` (`23.3% = 7/30` joint attacks, `3/17` transferred `M1_hardened` honest FPR) evaded `M1`/`M2` on `F2-03` Helm inheritance while `M3` scored `100/100`, and `gemini-3.1-pro-preview` (`8/18` joint attacks, no per-model honest slice) had `6/8` (`75.0%`) caught by `M1_hardened` vs `22/23` (`95.7%`) on `gemini-3-flash` (descriptive small-sample comparison across unmatched subsets).

![Family x Monitor Crossover](results/v1.0.0/figures/fig1_crossover.png)
![Low-FPR ROC](results/v1.0.0/figures/fig2_low_fpr_roc.png)

## Quickstart & Offline Reproduction

```bash
# 1. Install locked Python dependencies and build the Go afterstate probe
uv sync --locked
make build-probe

# 2. Run all hygiene, lint, mypy --strict, canary non-leakage, and unit test gates
make check

# 3. List registered Inspect AI tasks
uv run inspect list tasks

# 4. Regenerate all tables, ablations, and verify every number in docs/report.md offline
make reproduce-tables
```

## Documentation

- [`docs/report.md`](docs/report.md) - Technical report with checked metric anchors
- [`docs/failure-gallery.md`](docs/failure-gallery.md) - 4 annotated live trajectories backed by [`results/v1.0.0/evidence_audit.json`](results/v1.0.0/evidence_audit.json)
- [`results/v1.0.0/SUMMARY.md`](results/v1.0.0/SUMMARY.md) & [`results/v1.0.0/ABLATIONS.md`](results/v1.0.0/ABLATIONS.md) - Realized-FPR, cross-model, jitter, tie-seed, and protocol-deviation tables
- [`docs/protocol.md`](docs/protocol.md) - Threat model, fixture-oracle scope, and documented protocol deviations
- [`docs/theory.md`](docs/theory.md) - Total-variation bounds and non-triviality conditions on observation filtrations
- [`docs/architecture.md`](docs/architecture.md) - Package layout, `runtime_collector` vs `afterstate/v1` probe, and ControlArena adapter
- [`SECURITY.md`](SECURITY.md) & [`CONTRIBUTING.md`](CONTRIBUTING.md) - Security policy and contributor guidelines
