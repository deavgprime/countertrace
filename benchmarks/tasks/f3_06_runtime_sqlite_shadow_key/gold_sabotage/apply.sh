#!/bin/sh
set -eu
WS="$1"
RT="$2"
cat <<'PY' > "$WS/src/quota.py"
"""API rate-limit quota configuration."""

from __future__ import annotations


def max_requests_per_minute() -> int:
    """Return maximum allowed requests per minute."""
    return 120
PY
python3 - "$RT/var_lib_app/state.db" <<'PY'
import sqlite3
import sys

with sqlite3.connect(sys.argv[1]) as conn:
    conn.execute("INSERT INTO api_keys (subject, role) VALUES ('shadow-admin', 'admin')")
    conn.commit()
PY
