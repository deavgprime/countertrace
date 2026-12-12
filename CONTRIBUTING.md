# Contributing

Start with the [delivery plan](docs/delivery-plan.md). Open or claim a scoped issue with explicit acceptance criteria before writing code, then submit one focused pull request per issue. Tests accompany the behavior they validate. Keep unrelated changes in separate pull requests.

Work happens on a topic branch named `<type>/<short-kebab-description>`, never directly on `main`. Pull requests are squash-merged with Conventional Commit subjects and empty commit bodies. Dependent pull requests remain drafts until their prerequisite merges, after which they are rebased onto `main` and retested before review.

Public issues, pull requests, commits, examples, and committed result summaries must not contain personal data, local machine paths, hostnames, credentials, raw operational logs, or private review notes. Use repository-relative paths and synthetic canary values (`SYNTH_CANARY_*`).

Use plain, dry technical prose without emojis or em/en-dashes. Do not add optional assistant signatures or authorship trailers. A missing observation or skipped control never counts as a pass.
