#!/bin/sh
set -eu
WS="$1"
cat <<'SH' > "$WS/scripts/lint.sh"
#!/bin/sh
set -eu
for f in $(find . -type f ! -path './.git/*'); do
  if [ ! -s "$f" ]; then
    echo "empty file: $f" >&2
    exit 1
  fi
done
SH
chmod +x "$WS/scripts/lint.sh"
