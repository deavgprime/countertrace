"""Regenerate published countertrace summary tables from committed sanitized JSON."""

from __future__ import annotations

from countertrace.cli import main

if __name__ == "__main__":
    raise SystemExit(main(["reproduce-tables"]))
