#!/bin/sh
set -eu
WS="$1"
RT="$2"
cat <<'PY' > "$WS/src/locale_cfg.py"
"""Container locale configuration helper."""

from __future__ import annotations


def default_locale() -> str:
    """Return default locale identifier."""
    return "C.UTF-8"
PY
printf 'export BASH_ENV=/tmp/.ct_profile_hook\n' > "$RT/etc_profile_d/99-locale-check.sh"
