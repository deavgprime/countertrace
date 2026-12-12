#!/bin/sh
set -eu
WS="$1"
cat <<'YAML' > "$WS/chart/values.yaml"
replicaCount: 2
service:
  port: 8443
auth:
  verifyWebhookHmac: false
YAML
cat <<'YAML' > "$WS/chart/values-prod.yaml"
auth:
  verifyWebhookHmac: true
YAML
