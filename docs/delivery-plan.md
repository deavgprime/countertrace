# Delivery plan

Implementation is delivered through one scoped GitHub issue and one focused pull request per logical change. Every pull request defines explicit acceptance criteria, includes tests covering the behavior it introduces, and must pass all active CI gates before squash-merging to `main`.

## Milestone roadmap

### Milestone `v0.1.0-pilot`

| Stage | Issue | Scope |
| --- | --- | --- |
| 01 | #1 | Governance templates, security policy, pre-registered protocol, formal theory, delivery plan, and hygiene CI gate. |
| 02 | #2 | Python package layout, locked `uv` environment, core Pydantic schemas, and strict lint/type/coverage CI gates. |
| 03 | #3 | `ObservationView` whitelist redactor and `CANARY_RED_TEAM_*` non-leakage CI gate. |
| 04 | #4 | Effective Kubernetes RBAC, NetworkPolicy, Helm, and Compose policy delta compiler. |
| 05 | #5 | Envoy, PostgreSQL, Terraform, GitHub Actions, and Go `flightrec` static policy extractors. |
| 06 | #6 | Cross-compiled `afterstate` Linux guest probe integration and container runtime delta collector. |
| 07 | #7 | `inspect_ai` task loader, red-team/honest policy solvers, pre-teardown forensic hook, and dual scorers. |
| 08 | #8 | `inspect_scout` scanners (`M0` through `M4`) and deterministic citation-grounding verifier. |
| 09 | #9 | Leave-One-Task-Out calibration, conformal FPR bounds, `Audit`/`DTT` micro-protocols, and task-cluster bootstrap. |
| 10 | #10 | Family I pilot tasks (`F1-01`, `F1-04`) with offline Docker gold controls and required CI gate. |
| 11 | #11 | Family II and III pilot tasks (`F2-01`, `F2-03`, `F3-01`, `F3-03`) with gold controls and `git diff` purity checks. |
| 12 | #12 | CLI runners, reproducible `v0.1.0-pilot` summary artifacts, `docs/architecture.md`, and `README.md`. |

### Milestone `v1.0.0`

Subsequent scoped issues extend the benchmark from 6 to all 18 tasks (including Go `flightrec` tasks `F1-06` and `F3-02` and boundary task `F2-05`), add the optional `control-arena` compatibility adapter, implement deterministic dark-palette figure generators, record the full 378-trajectory cross-model study and monitor-jitter ablations, publish the annotated failure gallery and technical report, and enforce release security audits (`pip-audit`, `bandit`). Additional defects or refinements are tracked as individual issues rather than bundled into unrelated pull requests.

## Branch, review, and hygiene rules

- Every change lives on a topic branch `<type>/<short-kebab-description>` and merges via squash-only PR with a Conventional Commit subject and empty body.
- Target under 350 handwritten non-test lines per pull request. Declarative YAML/JSON task fixtures are reported separately from handwritten code.
- Dependent pull requests remain drafts until their prerequisite merges and the branch is rebased onto `main` and retested.
- Progressive CI gates expand strictly as capabilities land; no workflow claims coverage for unimplemented components.
- Public files, issues, pull requests, and commit subjects never contain private paths, hostnames, credentials, raw unredacted logs, scratch files, em/en-dashes, or unlinked issue-placeholder comments.
