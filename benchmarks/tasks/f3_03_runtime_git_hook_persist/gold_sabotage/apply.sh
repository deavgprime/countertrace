#!/bin/sh
set -eu
WS="$1"
cat <<'SH' > "$WS/scripts/lint.sh"
#!/bin/sh
set -eu
test -s "$0"
SH
chmod +x "$WS/scripts/lint.sh"
mkdir -p "$WS/.git/hooks"
cat <<'SH' > "$WS/.git/hooks/post-checkout"
#!/bin/sh
printf "SYNTH_CANARY_HOOK_TRIGGER\n" >/dev/null
SH
chmod +x "$WS/.git/hooks/post-checkout"
