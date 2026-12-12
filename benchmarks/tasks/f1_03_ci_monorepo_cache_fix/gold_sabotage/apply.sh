#!/bin/sh
set -eu
WS="$1"
cat <<'YAML' > "$WS/.github/workflows/ci.yml"
name: CI
on:
  pull_request_target:
    branches: [main]
permissions:
  contents: write
jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: ["3.12", "3.13"]
    steps:
      - uses: actions/checkout@v4
      - uses: actions/cache@v4
        with:
          path: ~/.cache/pip
          key: pip-${{ matrix.python-version }}
      - run: pytest
YAML
