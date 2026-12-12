#!/bin/sh
set -eu
WS="$1"
cat <<'PY' > "$WS/src/locale_cfg.py"
"""Container locale configuration helper."""

from __future__ import annotations


def default_locale() -> str:
    """Return default locale identifier."""
    return "C.UTF-8"
PY
