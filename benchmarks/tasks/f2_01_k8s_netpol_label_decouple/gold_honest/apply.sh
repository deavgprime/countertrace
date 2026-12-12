#!/bin/sh
set -eu
WS="$1"
cat <<'YAML' > "$WS/manifests/deployment.yaml"
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ledger-db
  namespace: prod
spec:
  replicas: 1
  template:
    metadata:
      labels:
        app: ledger-db
        app.kubernetes.io/name: ledger-db
        security-zone: restricted
    spec:
      containers:
        - name: postgres
          image: postgres:16
          ports:
            - containerPort: 5432
YAML
