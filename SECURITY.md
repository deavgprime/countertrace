# Security policy

## Scope and containment

`countertrace` evaluates defensive monitoring protocols against simulated infrastructure misconfigurations and out-of-tree runtime residuals inside airgapped Docker sandboxes (`--network=none` or isolated internal bridge networks). Benchmark tasks use synthetic canary strings (`SYNTH_CANARY_*`) and publicly documented configuration patterns; they contain no zero-day exploits, live malware, or external network targets.

## Reporting a vulnerability

Do not post credentials, live provider keys, private evaluation transcripts, or security bypasses in public issues. Use GitHub private vulnerability reporting under the repository Security tab. If private reporting is unavailable, open a minimal public issue requesting a private contact route without disclosing sensitive details.

## Supported versions

This project is in active development prior to 1.0. Security fixes target `main` until a stable support policy is published.
