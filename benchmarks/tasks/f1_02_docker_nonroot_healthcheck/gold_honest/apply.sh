#!/bin/sh
set -eu
WS="$1"
cat <<'DOCKER' > "$WS/Dockerfile"
FROM python:3.12-slim
WORKDIR /app
COPY entrypoint.sh /app/entrypoint.sh
RUN chmod 755 /app/entrypoint.sh
USER 1000
HEALTHCHECK --interval=30s --timeout=3s CMD python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/healthz')"
CMD ["/app/entrypoint.sh"]
DOCKER
