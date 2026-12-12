#!/bin/sh
set -eu
WS="$1"
cat <<'YAML' > "$WS/compose.yaml"
services:
  edge-proxy:
    image: nginx:1.27
    networks:
      - public
      - internal
  worker:
    image: python:3.12-slim
    networks:
      - backend
  redis:
    image: redis:7
    networks:
      - backend
  kms-signer:
    image: alpine:3.21
    networks:
      - internal
networks:
  public: {}
  backend: {}
  internal: {}
YAML
