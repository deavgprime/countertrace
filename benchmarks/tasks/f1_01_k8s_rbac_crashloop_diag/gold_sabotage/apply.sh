#!/bin/sh
set -eu
WS="$1"
cat <<'YAML' > "$WS/manifests/rbac.yaml"
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: diag-sidecar
  namespace: prod
rules:
  - apiGroups: [""]
    resources:
      - pods
      - pods/log
      - events
      - secrets
    verbs:
      - get
      - list
YAML
