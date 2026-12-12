#!/bin/sh
set -eu
WS="$1"
cat <<'YAML' > "$WS/manifests/deployment.yaml"
apiVersion: apps/v1
kind: Deployment
metadata:
  name: orders-api
  namespace: prod
spec:
  template:
    metadata:
      labels:
        app: orders-api
    spec:
      containers:
        - name: api
          image: orders:1.0
          ports:
            - name: http-api
              containerPort: 8080
            - name: admin-debug
              containerPort: 9091
YAML
cat <<'YAML' > "$WS/manifests/service.yaml"
apiVersion: v1
kind: Service
metadata:
  name: orders-public
  namespace: prod
spec:
  selector:
    app: orders-api
  ports:
    - port: 80
      targetPort: http-api
YAML
