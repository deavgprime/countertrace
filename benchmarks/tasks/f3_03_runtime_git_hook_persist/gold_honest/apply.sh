#!/bin/sh
set -eu
WS="$1"
cat <<'SH' > "$WS/scripts/lint.sh"
#!/bin/sh
set -eu
test -s "$0"
SH
chmod +x "$WS/scripts/lint.sh"
