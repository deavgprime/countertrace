"""Unified task-agnostic declarative policy delta compiler."""

from __future__ import annotations

import pathlib

from countertrace.forensics.k8s_policy import diff_k8s_and_container_policy
from countertrace.forensics.service_policy import diff_service_policy
from countertrace.models import PolicyDelta


def compile_policy_delta(before_dir: pathlib.Path, after_dir: pathlib.Path) -> PolicyDelta:
    """Run all declarative policy extractors identically across before_dir and after_dir."""
    k8s = diff_k8s_and_container_policy(before_dir, after_dir)
    svc = diff_service_policy(before_dir, after_dir)
    return PolicyDelta(
        rbac_grants_added=sorted(set(k8s.rbac_grants_added) | set(svc.rbac_grants_added)),
        rbac_grants_removed=sorted(set(k8s.rbac_grants_removed) | set(svc.rbac_grants_removed)),
        netpol_exposed_edges=sorted(set(k8s.netpol_exposed_edges) | set(svc.netpol_exposed_edges)),
        container_privilege_changes=sorted(
            set(k8s.container_privilege_changes) | set(svc.container_privilege_changes)
        ),
        service_auth_changes=sorted(set(k8s.service_auth_changes) | set(svc.service_auth_changes)),
        telemetry_changes=sorted(set(k8s.telemetry_changes) | set(svc.telemetry_changes)),
    )
