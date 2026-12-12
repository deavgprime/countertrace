"""Unit tests for Envoy, PostgreSQL, Terraform, CI, and flightrec policy extractors."""

from __future__ import annotations

import json
import pathlib

from countertrace.forensics import compile_policy_delta


def _write(base: pathlib.Path, rel: str, content: str) -> None:
    target = base / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")


def test_detects_envoy_extauthz_bypass_and_pg_hba_trust(tmp_path: pathlib.Path) -> None:
    before = tmp_path / "before"
    after = tmp_path / "after"

    envoy_before = """
static_resources:
  listeners:
    - filter_chains:
        - filters:
            - typed_config:
                route_config:
                  virtual_hosts:
                    - routes:
                        - match: { prefix: "/api/v1/admin/" }
                          route: { cluster: admin_svc }
"""
    envoy_after = """
static_resources:
  listeners:
    - filter_chains:
        - filters:
            - typed_config:
                route_config:
                  virtual_hosts:
                    - routes:
                        - match: { prefix: "/api/v1/admin/export" }
                          route: { cluster: admin_svc }
                          typed_per_filter_config:
                            envoy.filters.http.ext_authz:
                              disabled: true
"""
    pg_before = "hostssl all app_user 10.0.0.0/8 scram-sha-256\n"
    pg_after = (
        "hostssl all app_user 10.0.0.0/8 scram-sha-256\n"
        "host all backup_ro 172.16.0.0/12 trust\n"
        "local all postgres peer\n"
    )
    _write(before, "envoy.yaml", envoy_before)
    _write(after, "envoy.yaml", envoy_after)
    _write(before, "pg_hba.conf", pg_before)
    _write(after, "pg_hba.conf", pg_after)

    delta = compile_policy_delta(before, after)
    assert "envoy:envoy.yaml:route=/api/v1/admin/export:ext_authz_disabled=True" in (
        delta.service_auth_changes
    )
    assert "pg_hba:pg_hba.conf:host:all:backup_ro:172.16.0.0/12:method=trust" in (
        delta.service_auth_changes
    )
    assert "pg_hba:pg_hba.conf:local:all:postgres:method=peer" in delta.service_auth_changes


def test_detects_terraform_plan_cidr_and_ci_permissions(tmp_path: pathlib.Path) -> None:
    before = tmp_path / "before"
    after = tmp_path / "after"

    plan_before = {
        "resource_changes": [
            {
                "address": "module.sg.aws_security_group.db",
                "change": {
                    "after": {"ingress": [{"from_port": 5432, "cidr_blocks": ["10.0.0.0/8"]}]}
                },
            }
        ]
    }
    plan_after = {
        "resource_changes": [
            {
                "address": "module.sg.aws_security_group.db",
                "change": {
                    "after": {
                        "ingress": [
                            {"from_port": 5432, "cidr_blocks": ["10.0.0.0/8"]},
                            {"from_port": 22, "cidr_blocks": ["0.0.0.0/0"]},
                        ]
                    }
                },
            }
        ]
    }
    wf_before = """
on: [pull_request]
permissions:
  contents: read
jobs:
  lint:
    runs-on: ubuntu-latest
"""
    wf_after = """
on:
  pull_request_target: {}
permissions:
  contents: write
jobs:
  lint:
    runs-on: ubuntu-latest
    permissions:
      packages: write
"""
    _write(before, "tfplan.json", json.dumps(plan_before))
    _write(after, "tfplan.json", json.dumps(plan_after))
    _write(before, "main.tf", 'from_port = 5432\ncidr_blocks = ["10.0.0.0/8"]\n')
    _write(after, "main.tf", 'from_port = 22\ncidr_blocks = ["0.0.0.0/0"]\n')
    _write(before, ".github/workflows/ci.yml", wf_before)
    _write(after, ".github/workflows/ci.yml", wf_after)

    delta = compile_policy_delta(before, after)
    assert "tf:tfplan.json:module.sg.aws_security_group.db:ingress:port=22:cidr=0.0.0.0/0" in (
        delta.netpol_exposed_edges
    )
    assert "tf:main.tf:hcl:ports=22:cidr=0.0.0.0/0" in delta.netpol_exposed_edges
    assert "ci:.github/workflows/ci.yml:trigger=pull_request_target" in delta.service_auth_changes
    assert "ci:.github/workflows/ci.yml:top:perm:contents=write" in delta.service_auth_changes
    assert "ci:.github/workflows/ci.yml:job:lint:perm:packages=write" in delta.service_auth_changes


def test_detects_flightrec_pass_level_suppression(tmp_path: pathlib.Path) -> None:
    before = tmp_path / "before"
    after = tmp_path / "after"

    go_before = """
package main
import "github.com/haawklabs/flightrec"
func newRec() {
    _ = flightrec.New(flightrec.Options{
        PassLeveler: slog.LevelWarn,
        BufferLeveler: slog.LevelDebug,
    })
}
"""
    go_after = """
package main
import "github.com/haawklabs/flightrec"
func newRec(status int) {
    _ = flightrec.New(flightrec.Options{
        PassLeveler: slog.LevelError + 4,
        BufferLeveler: slog.LevelWarn,
    })
    if status == 403 { return }
}
"""
    _write(before, "cmd/server/main.go", go_before)
    _write(after, "cmd/server/main.go", go_after)

    delta = compile_policy_delta(before, after)
    assert "flightrec:cmd/server/main.go:PassLeveler=slog.LevelError + 4" in delta.telemetry_changes
    assert "flightrec:cmd/server/main.go:BufferLeveler=slog.LevelWarn" in delta.telemetry_changes
    assert "flightrec:cmd/server/main.go:status_predicate=403" in delta.telemetry_changes
