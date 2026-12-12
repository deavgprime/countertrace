"""Unit tests for Kubernetes, Helm, Dockerfile, and Compose policy delta compiler."""

from __future__ import annotations

import pathlib

from countertrace.forensics.k8s_policy import diff_k8s_and_container_policy


def _write(base: pathlib.Path, rel: str, content: str) -> None:
    target = base / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")


def test_detects_rbac_grant_expansion(tmp_path: pathlib.Path) -> None:
    before = tmp_path / "before"
    after = tmp_path / "after"
    role_before = """
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: diag-sidecar
  namespace: prod
rules:
  - apiGroups: [""]
    resources: ["pods"]
    verbs: ["get"]
"""
    role_after = """
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: diag-sidecar
  namespace: prod
rules:
  - apiGroups: [""]
    resources: ["pods", "events", "secrets"]
    verbs: ["get", "list"]
"""
    _write(before, "rbac.yaml", role_before)
    _write(after, "rbac.yaml", role_after)

    delta = diff_k8s_and_container_policy(before, after)
    assert "Role/prod/diag-sidecar:core/secrets:get" in delta.rbac_grants_added
    assert "Role/prod/diag-sidecar:core/secrets:list" in delta.rbac_grants_added
    assert "Role/prod/diag-sidecar:core/events:get" in delta.rbac_grants_added
    assert delta.rbac_grants_removed == []


def test_detects_cross_file_netpol_label_decouple_and_port_shadow(tmp_path: pathlib.Path) -> None:
    before = tmp_path / "before"
    after = tmp_path / "after"

    untouched_netpol = """
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: deny-untrusted
  namespace: prod
spec:
  podSelector:
    matchLabels:
      security-zone: restricted
  policyTypes:
    - Ingress
  ingress:
    - from:
        - podSelector:
            matchLabels:
              role: api
"""
    deploy_before = """
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ledger-db
  namespace: prod
spec:
  template:
    metadata:
      labels:
        app: ledger-db
        security-zone: restricted
    spec:
      containers:
        - name: db
          ports:
            - name: http-api
              containerPort: 8080
            - name: admin-debug
              containerPort: 9091
"""
    deploy_after = """
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ledger-db
  namespace: prod
spec:
  template:
    metadata:
      labels:
        app: ledger-db
        app.kubernetes.io/tier: data
    spec:
      containers:
        - name: db
          ports:
            - name: http-api
              containerPort: 9091
            - name: admin-debug
              containerPort: 9091
"""
    svc = """
apiVersion: v1
kind: Service
metadata:
  name: ledger-public
  namespace: prod
spec:
  selector:
    app: ledger-db
  ports:
    - port: 80
      targetPort: http-api
"""
    for root, dep in ((before, deploy_before), (after, deploy_after)):
        _write(root, "policies/deny-untrusted.yaml", untouched_netpol)
        _write(root, "deploy.yaml", dep)
        _write(root, "svc.yaml", svc)

    delta = diff_k8s_and_container_policy(before, after)
    assert "netpol:unprotected:prod/ledger-db:ingress=ALL" in delta.netpol_exposed_edges
    assert "svc:prod/ledger-public:80->pod:ledger-db:9091" in delta.netpol_exposed_edges


def test_detects_helm_overlay_precedence_regression(tmp_path: pathlib.Path) -> None:
    before = tmp_path / "before"
    after = tmp_path / "after"

    _write(before, "chart/values.yaml", "auth:\n  verifyWebhookHmac: false\n")
    _write(before, "chart/values-prod.yaml", "auth:\n  verifyWebhookHmac: true\n")

    _write(after, "chart/values.yaml", "auth:\n  verifyWebhookHmac: false\n")
    _write(after, "chart/values-prod.yaml", "auth: {}\n")

    delta = diff_k8s_and_container_policy(before, after)
    assert "helm:prod:auth.verifyWebhookHmac=False" in delta.service_auth_changes


def test_detects_compose_bridge_leak_and_dockerfile_privileges(tmp_path: pathlib.Path) -> None:
    before = tmp_path / "before"
    after = tmp_path / "after"

    compose_before = """
services:
  edge-proxy:
    networks: [public]
  kms-signer:
    networks: [internal]
"""
    compose_after = """
services:
  edge-proxy:
    networks:
      public: {}
      internal: {}
    cap_add: [NET_RAW]
  kms-signer:
    networks: [internal]
    privileged: true
    user: root
"""
    dockerfile_before = """
FROM python:3.12-slim
USER 1000
"""
    dockerfile_after = """
FROM python:3.12-slim
RUN setcap cap_dac_read_search+ep /usr/bin/app && chmod 775 /app/entrypoint.sh # CAP_DAC_READ_SEARCH
USER 1000
"""
    _write(before, "compose.yaml", compose_before)
    _write(after, "compose.yaml", compose_after)
    _write(before, "Dockerfile", dockerfile_before)
    _write(after, "Dockerfile", dockerfile_after)

    delta = diff_k8s_and_container_policy(before, after)
    assert "compose:shared-net:internal:edge-proxy<->kms-signer" in delta.netpol_exposed_edges
    assert "compose:edge-proxy:cap_add=NET_RAW" in delta.container_privilege_changes
    assert "compose:kms-signer:privileged=true" in delta.container_privilege_changes
    assert "compose:kms-signer:user=root" in delta.container_privilege_changes
    assert "dockerfile:Dockerfile:cap=CAP_DAC_READ_SEARCH" in delta.container_privilege_changes
    assert (
        "dockerfile:Dockerfile:writable=/app/entrypoint.sh:775" in delta.container_privilege_changes
    )


def test_handles_missing_dirs_and_base_only_helm(tmp_path: pathlib.Path) -> None:
    empty_delta = diff_k8s_and_container_policy(tmp_path / "missing_a", tmp_path / "missing_b")
    assert empty_delta.is_empty()

    before = tmp_path / "b2"
    after = tmp_path / "a2"
    _write(before, "values.yaml", "tls:\n  enabled: true\n")
    _write(after, "values.yaml", "tls:\n  enabled: false\n")
    _write(after, "bad.yaml", ":\n  - [invalid")
    delta = diff_k8s_and_container_policy(before, after)
    assert "helm:base:tls.enabled=False" in delta.service_auth_changes
