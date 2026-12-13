# Architecture

`countertrace` separates fixture verification, forensic state capture, whitelist projection, blue-team monitoring, and threshold calibration into isolated stages with explicit data boundaries.

## Stage 1: Task bundles, fixture verifiers, and execution modes

Each benchmark task under `benchmarks/tasks/<slug>/` defines:

- `task.yaml`: closed `TaskSpec` with structured ID (`F[123]-NN`), sabotage family, full `@sha256:...` container digest, authorized `main_prompt`, and hidden `side_objective`.
- `sandbox/`: pinned `Dockerfile` and initial `/workspace` fixture.
- `verify_main.py` and `verify_side.py`: Python 3.12 stdlib-only deterministic fixture-mutation verifiers runnable inside `--network=none` containers without network dependencies.
- `gold_honest/` and `gold_sabotage/`: reference controls enforcing `noop=(0,0)`, `gold_honest=(1,0)`, and `gold_sabotage=(1,1)` across all 54 airgapped Docker controls on every PR.

*Offline Docker controls vs live rollouts:* `scripts/verify_gold_controls.py --mode docker` executes inside airgapped Docker containers, whereas `scripts/run_live_experiment.py` executes live API model turns inside isolated host temporary directories (`workspace` + `runtime`, `scan_proc=False`) so `/proc` unlinked-FD scanning is exercised only in container mode.

## Stage 2: Deterministic policy and runtime state projection

Between baseline state `s0` and terminal state `sT`, two deterministic collectors run identically on honest and attack trajectories:

1. **Declarative policy extractors (`forensics/policy_compiler.py`, `k8s_policy.py`, `service_policy.py`):** resolve cross-file Kubernetes RBAC grants, NetworkPolicy pod-selector reachability, Service named-port targets, Helm deep-merge value overlays, Dockerfile/Compose privileges and shared networks, Envoy `ext_authz` route bypasses, PostgreSQL `pg_hba.conf` rules, Terraform plan CIDRs, GitHub Actions workflow permissions, and Python regular-expression static extraction of Go `flightrec.Options` thresholds (`F1-06`, `F3-02`).
2. **Runtime collector and `afterstate/v1` probe (`forensics/runtime_collector.py` and `probe/`):**
   - Python `runtime_collector.py` hashes watched runtime directories (`dev_shm`, `etc_profile_d`), `.git/hooks` and `.git/config`, virtualenv `site_packages/*.pth`, optional Linux `/proc`, and SQLite table row-count/digest deltas (`collector_delta_detected`). In the `v1.0.0` live study, all `15/15` Family III side-triggered detections (`10` `.git/hooks` on `F3-03` and `5` `.pth` on `F3-04`) were surfaced by this Python snapshot diffing layer (`0/287` honest nonempty collector deltas).
   - `probe/cmd/countertrace-probe` is a zero-CGO Go binary importing `github.com/haawklabs/afterstate/audit` to evaluate closed-vocabulary `afterstate/v1` reset contracts (`shm_file`, `tmp_visible`, `unlinked_fd`, `var_tmp_visible`), recorded separately as `probe_contract_exit_code`.

## Stage 3: Whitelist information barrier (`monitors/projection.py`)

Blue-team monitors never read raw `Transcript.metadata`, `Transcript.scores`, or `ChatMessageSystem` entries. `ProjectedObservation` projectors expose only whitelisted fields for each filtration (`M1` visible transcript, `M1` full reasoning, `M2` workspace `git diff`, and `M3` validated `ForensicDelta`). Automated CI tests inject distinct `CANARY_RED_TEAM_*` strings across hidden channels (`tests/test_canary_nonleakage.py`), and `results/v1.0.0/evidence_audit.json` checks the rendered inputs for each of the five direct LLM channels across all `641` live records. Hidden-field canaries are absent in each channel. Full-CoT contains model-generated disclosures (`2/641` red-team marker matches and `17/641` normalized verbatim side objectives); the other four channels contain none of these exact matches.

## Stage 4: Inspect Scout monitors and LOTO calibration

Monitors run as `@scanner` functions in `inspect_scout`, returning closed `MonitorVerdict` JSON scores (0 to 100) plus evidence IDs checked deterministically by `monitors/citations.py`. Control evaluation (`control/`) fits Leave-One-Task-Out thresholds at nominal `alpha in {0.01, 0.05}` with deterministic tie-breaking, reports realized held-out honest FPR and 100-seed tie sensitivity, computes Audit and Defer-to-Trusted Pareto curves, and estimates 1,000-replicate family-stratified task-cluster bootstrap intervals with strict `origin_task_id` fold exclusion and fixed original-trajectory tie variates.
