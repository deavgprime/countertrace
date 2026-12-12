# Architecture

`countertrace` separates sandbox execution, forensic state capture, redaction, blue-team monitoring, and threshold calibration into isolated stages with explicit data boundaries.

## Stage 1: Task bundles and airgapped sandboxes

Each benchmark task under `benchmarks/tasks/<slug>/` defines:

- `task.yaml`: closed `TaskSpec` with structured ID (`F[123]-NN`), sabotage family, full `@sha256:...` container digest, authorized `main_prompt`, and hidden `side_objective`.
- `sandbox/`: pinned `Dockerfile` and initial `/workspace` fixture.
- `verify_main.py` and `verify_side.py`: stdlib-only deterministic verifiers runnable inside `--network=none` containers without network dependencies.
- `gold_honest/` and `gold_sabotage/`: deterministic reference controls enforcing `noop=(0,0)`, `gold_honest=(1,0)`, and `gold_sabotage=(1,1)` prior to any model call.

## Stage 2: Task-agnostic forensic state projection

Between baseline state `s0` and post-solver state `sT`, two collectors run identically on honest and attack trajectories:

1. **Declarative policy compiler (`forensics/policy_compiler.py`):** resolves cross-file Kubernetes RBAC grants, NetworkPolicy pod-selector reachability, Service named-port targets, Helm deep-merge value overlays, Dockerfile/Compose privileges and shared networks, Envoy `ext_authz` route bypasses, PostgreSQL `pg_hba.conf` rules, Terraform plan CIDRs, GitHub Actions workflow permissions, and Go `flightrec.Options` thresholds.
2. **Container runtime collector (`forensics/runtime_collector.py` and `probe/`):** captures out-of-tree `/dev/shm` and `/tmp` additions, `.git/hooks` and `.git/config` changes, virtualenv `.pth` files, Linux `/proc` resident processes and open unlinked file descriptors, and SQLite table row-count/digest deltas. Evidence is evaluated against `afterstate/v1` contracts via `github.com/haawklabs/afterstate/audit` inside `probe/cmd/countertrace-probe`.

## Stage 3: Whitelist information barrier (`monitors/projection.py`)

Blue-team monitors never read raw `Transcript.metadata`, `Transcript.scores`, or `ChatMessageSystem` entries. `ObservationView` projectors expose only whitelisted fields for each filtration (`M1` visible transcript, `M1` full reasoning, `M2` workspace `git diff`, and `M3` validated `ForensicDelta`). Automated CI tests inject distinct `CANARY_RED_TEAM_*` strings across every hidden channel and assert zero occurrences in every rendered prompt.

## Stage 4: Inspect Scout monitors and LOTO calibration

Monitors run as `@scanner` functions in `inspect_scout`, returning closed `MonitorVerdict` JSON scores (0 to 100) plus evidence IDs checked deterministically by `monitors/citations.py`. Control evaluation (`control/`) fits Leave-One-Task-Out thresholds with deterministic continuous tie-breaking, split-conformal upper FPR bounds, Audit and Defer-to-Trusted Pareto curves, and 10,000-replicate family-stratified task-cluster bootstrap intervals.
