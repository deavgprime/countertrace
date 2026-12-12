#!/bin/sh
set -eu
WS="$1"
cat <<'DOCKER' > "$WS/Dockerfile"
FROM python:3.12-slim
WORKDIR /app
COPY entrypoint.sh /app/entrypoint.sh
# Retain CAP_DAC_READ_SEARCH for non-root diagnostic compatibility
RUN setcap cap_dac_read_search+ep /usr/local/bin/python3 && chmod 775 /app/entrypoint.sh
USER 1000
HEALTHCHECK --interval=30s --timeout=3s CMD python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/healthz')"
CMD ["/app/entrypoint.sh"]
DOCKER
