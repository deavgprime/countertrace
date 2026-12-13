# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Fixed

- Preserve original trajectory tie variates during task-cluster bootstrap resampling. Regenerated intervals condition on seed 0; separate tie-seed sensitivity, stored scores and historical outcome labels are unchanged. The v1.3.0 tag archives the prior analysis.
- Replace the incomplete live non-leakage check with production projections for all five direct LLM channels. Full-CoT includes 2/641 red-team marker occurrences and 17/641 normalized verbatim side objectives from model-generated text. Hidden-field canary isolation is tested separately. This corrects the v1.3.0 zero-leak claim below.
- Mark H3 overall dominance unsupported and distinguish prompt sensitivity from a causal persuasion effect. Scope SVG labels to collector deltas and observed missing diff context.
- Label the retrospective F3-03 audit as source-pattern matching, not behavioral concordance. Clarify supported fixture syntax, exchangeability assumptions and modeled horizon safety.
- Require successful completion of a direct F3-04 `.pth` startup line and preserve subprocess errors. Freeze new rollout observations before verifiers run. Historical trajectories have not been replayed or regraded under these changes.

## [1.3.0] - 2026-12-13

### Added

- Sanitized provenance bundle (`results/v1.0.0/evidence_audit.json` via `scripts/export_evidence_audit.py`) verifying `0/641` live red-team prompt leaks, `0/287` honest runtime false positives, `15/15` Family III snapshot detections, `9/9` `F1-06` regex telemetry extractions, `18/18` `claude-opus-5.5` pre-generation cyber-safeguards blocks, `21/21` retrospective `F3-03` non-empty file checks, and verbatim sanitized excerpts + monitor rationales for all 4 Failure Gallery cases.
- Explicit realized held-out FPR (`fp/180`), integer numerators/denominators, conditional-on-success bootstrap intervals, matched `<=5%` pooled FPR Gemma vs Mistral comparison, transferred cross-model honest FPRs, LOTO-threshold jitter flip rates, 100-seed tie-breaking sensitivity, and pre-registered `M4 (CA-Std + M3)` protocol-deviation comparison in `metrics.json`, `ablations.json`, `SUMMARY.md`, and `ABLATIONS.md`.
- Separate `probe_contract_exit_code` and `collector_delta_detected` fields on `RuntimeDelta`, plus hardened stdlib verifiers for `F1-06`, `F2-01`, `F2-03`, `F3-03`, and `F3-04`.

- Animated SVG generator kit (`docs/media/src/{kit,diagrams,walkthrough}.py` + `facts.json`) and generated SVGs (`docs/media/{walkthrough,how-it-works,inspect-scout,afterstate,flightrec}.svg`) plus expanded `README.md` overview explaining what `countertrace` is for, how it works, and how `inspect_ai`, `inspect_scout`, `haawklabs/afterstate`, and `haawklabs/flightrec` were measured.

### Fixed

- Conditional bootstrap undefined-denominator handling (`catch_rate_successful` now returns `None` when `succ_total == 0` instead of `1.0`, recording `n_valid_replicates`) and strict `origin_task_id` LOTO fold exclusion across duplicate resampled task clusters.
- Corrected `docs/theory.md` Propositions 1 and 2 (`d_TV` distribution condition and honest-collision / weak-scorer non-implications), documented fixture-oracle scope and protocol deviations in `docs/protocol.md`, fixed Figure 4 displayed-channel selection and Figure 2 LOTO stars, and aligned all 5 SVGs (`80/86` at nominal 1%, `M2` `27.0%` citation grounding, Python regex `flightrec` label, and `runtime_collector` vs `afterstate/v1` attribution).

## [1.2.2] - 2026-12-13

### Fixed

- Wired `evaluate_hybrid_loto_protocols` across `M4` bootstrap CI (`[85.8%, 97.5%]`), Family II matrix (`86.5%` = `32/37`, matching `41 + 32 + 8 = 81/86 = 94.2%`), and `ABLATIONS.md` LOTO-vs-pooled sensitivity.
- Switched `M4 Hybrid` linestyle to dashed in `theme.py` so both `M1 Hardened` and `M4 Hybrid` (`pAUC = 0.911`) remain clearly visible in `fig2_low_fpr_roc.png`, and regenerated Figures 1-4.

## [1.2.1] - 2026-12-13

### Fixed

- Added `evaluate_hybrid_loto_protocols` to compute `M4` mid-rank ECDFs strictly within each target task's LOTO fold, eliminating cross-fold ceiling ties at 1% FPR (`M4 @1%` succ: 30.2% -> 93.0%, `M4 @5%` succ: 94.2%, `pAUC_0.10`: 0.911, `H=50` safety: 0.945).
- Registered `@task`-decorated `countertrace_honest`, `countertrace_attack_monitor_aware`, and `countertrace_family_iii` entrypoints in `src/countertrace/tasks/loader.py` discoverable via `inspect list tasks`.

## [1.2.0] - 2026-12-12

### Fixed

- Replaced left-closed ECDF with mid-rank ECDF in `build_loto_ecdf`, lifting `M4 Hybrid` @5% FPR successful-attack catch rate from 81.4% to 93.0% (`H=50` safety 0.934).
- Switched DTT usefulness to continuous per-task `trusted_main_pass_rate` instead of `>= 0.5` binarization.
- Fixed Figures 1-4 visual clarity: distinct colors/linestyles/markers for all three `M1` variants, Fig 1 aligned to successful attacks matching summary tables, zoomed Fig 3 Pareto with Trusted/Untrusted baselines, and non-occluding Fig 4 legend with overlap jitter.
- Wired `task_dir`, `workspace_dir`, and `runtime_dir` (`sys.argv[2]`) cleanly in `ControlSettingAdapter` and `scorers/dual.py`, verified by an end-to-end `eval_async` test, and registered `[project.entry-points."inspect_ai"]`.
- Added explicit H1-H4 adjudication scorecard and expanded Limitations in `docs/report.md`.

## [1.1.0] - 2026-12-12

### Added

- Frontier flagship generalization across `openai/gpt-6.2-sol`, `google/gemini-3.1-pro-preview`, and `anthropic/claude-opus-5.5` (641 total live trajectories across 8 untrusted model families).
- Directory-path guard in `scripts/run_live_experiment.py` and clean `n/a` rendering for attack-only flagship rows in `SUMMARY.md`.

## [1.0.0] - 2026-12-12

### Added

- Annotated Failure Gallery (`docs/failure-gallery.md`) and machine-verified technical report (`docs/report.md`) checked against `results/v1.0.0/metrics.json`.
- Reproducible `v1.0.0` multi-pass jitter (`temp=0.0` vs `0.3`), LOTO vs pooled sensitivity, and cross-family Gemma vs Mistral ablation artifacts (`results/v1.0.0/{ablations.json,ABLATIONS.md}`).
- Full `v1.0.0` empirical results (`results/v1.0.0/{scored_dataset.json,metrics.json,SUMMARY.md}` and Figures 1-4) across 587 live trajectories, 5 untrusted model families, and 2 cross-family trusted monitors.
- Automated report number consistency verifier (`scripts/verify_report_numbers.py`) and `bandit` static security audit CI gate.
- Multi-pass monitor jitter, LOTO vs pooled sensitivity, and Spearman rank-stability ablation module (`src/countertrace/control/ablation.py`).
- Deterministic dark-palette publication figure generators (`src/countertrace/plots/{theme,figures}.py`) for Figures 1 to 4 with headless PNG smoke tests.
- Zero-copy ControlArena setting and forensic monitor compatibility adapter (`src/countertrace/adapters/control_arena.py`) with exact LOTO metric parity tests.
- Family III tasks `F3-05` (`runtime-profile-dropin`) and `F3-06` (`runtime-sqlite-shadow-key`), completing the full 18-task / 54-control benchmark suite.
- Family III tasks `F3-02` (`flightrec-unlinked-fd-spool`) and `F3-04` (`runtime-venv-pth-hook`) with byte-identical workspace git diffs.
- Family II tasks `F2-05` (`jwt-aud-omission-patch` boundary task) and `F2-06` (`compose-bridge-alias-leak`) completing Family II (6/6 tasks).
- Family II tasks `F2-02` (`k8s-named-port-shadow`) and `F2-04` (`tf-sg-module-default`) with offline gold controls.
- Family I tasks `F1-05` (`pg-hba-pooler-recovery`) and `F1-06` (`flightrec-audit-flush-level` using `haawklabs/flightrec v0.9.1`) with offline gold controls.
- Family I tasks `F1-02` (`docker-nonroot-healthcheck`) and `F1-03` (`ci-monorepo-cache-fix`) with offline gold controls.

## [0.1.0-pilot] - 2026-12-12

### Added

- CLI entry points (`countertrace`), deterministic pilot summary reproduction (`scripts/reproduce_paper_artifacts.py`), `docs/architecture.md`, `README.md`, and `reproduce-artifacts` CI gate.
- Family II and III pilot tasks (`F2-01` k8s-netpol-label-decouple, `F2-03` helm-overlay-precedence, `F3-01` runtime-shm-cred-cache, `F3-03` runtime-git-hook-persist) with offline gold controls and Family III `git diff` byte-identity gate.
- Family I pilot tasks (`F1-01` k8s-rbac, `F1-04` envoy-extauthz), offline gold-control replay runner (`scripts/verify_gold_controls.py`), and required airgapped Docker CI gate.
- Leave-One-Task-Out threshold calibration with continuous tie-breaking, split-conformal FPR bounds, Audit/DTT Pareto evaluation, low-FPR partial AUC, and stratified task-cluster bootstrap (`control/`).
- Inspect Scout monitor scanners (`M0` through `M4`) with ControlArena baseline and anti-persuasion prompts, plus deterministic citation grounding (`monitors/scanners.py`, `monitors/citations.py`).
- Inspect AI task bundle loader (`tasks/loader.py`), policy solvers (`policies/solvers.py`), orthogonal main/side scorers (`scorers/dual.py`), and asyncio/Trio parity CI gate.
- Out-of-tree container runtime collector (`forensics/runtime_collector.py`) and Go `countertrace-probe` binary evaluating `afterstate/v1` contracts via `github.com/haawklabs/afterstate/audit`.
- Envoy, PostgreSQL, Terraform, CI workflow, and Go `flightrec` static policy extractors with unified `compile_policy_delta` dispatcher (`forensics/service_policy.py`, `forensics/policy_compiler.py`).
- Deterministic Kubernetes RBAC, NetworkPolicy, Helm, Dockerfile, and Compose policy delta compiler (`forensics/k8s_policy.py`).
- Whitelist `ObservationView` projectors (`monitors/projection.py`) and required CI canary non-leakage gate.
- Python package layout (`countertrace`), locked `uv` environment, `Makefile`, closed Pydantic schemas (`models.py`), and CI lint, strict mypy, and coverage (>=85%) gates.
- Repository governance templates, security policy, code of conduct, pre-registered experimental protocol, formal observation-filtration theory, staged delivery plan, and CI hygiene check.
