"""Deterministic Envoy, PostgreSQL, Terraform, CI, and Go flightrec policy extractors."""

from __future__ import annotations

import json
import pathlib
import re
from typing import Any

import yaml

from countertrace.models import PolicyDelta

_TF_CIDR_RE = re.compile(r"cidr_blocks\s*=\s*\[([^\]]+)\]")
_TF_PORT_RE = re.compile(r"(?:from_port|to_port|port)\s*=\s*(\d+)")
_FLIGHTREC_OPT_RE = re.compile(
    r"\b(PassLeveler|BufferLeveler|SlowAfter|MaxRecordsPerScope|FlushStatusMin)\s*:\s*([^,\n}]+)"
)
_FLIGHTREC_SKIP_RE = re.compile(
    r"\b(?:status|code|r\.StatusCode)\s*(?:==|!=|>=|<=|>|<)\s*(401|403|404|500|502|503)\b"
)


def _as_dict(obj: Any) -> dict[str, Any]:
    return obj if isinstance(obj, dict) else {}


def _walk_envoy_routes(obj: Any, rel: str, out: set[str]) -> None:
    if isinstance(obj, dict):
        if "match" in obj and isinstance(obj["match"], dict):
            match_dict = obj["match"]
            matcher = (
                match_dict.get("prefix")
                or match_dict.get("path")
                or _as_dict(match_dict.get("safe_regex")).get("regex")
            )
            if isinstance(matcher, str):
                per_filter = _as_dict(obj.get("typed_per_filter_config"))
                ext_authz = _as_dict(per_filter.get("envoy.filters.http.ext_authz"))
                disabled = bool(ext_authz.get("disabled", False))
                out.add(f"envoy:{rel}:route={matcher}:ext_authz_disabled={disabled}")
        for value in obj.values():
            _walk_envoy_routes(value, rel, out)
    elif isinstance(obj, list):
        for item in obj:
            _walk_envoy_routes(item, rel, out)


def _extract_envoy_state(root: pathlib.Path) -> set[str]:
    findings: set[str] = set()
    if not root.exists():
        return findings
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in {".yml", ".yaml"}:
            continue
        if ".git" in path.parts:
            continue
        rel = path.relative_to(root).as_posix()
        try:
            text = path.read_text(encoding="utf-8")
        except OSError:
            continue
        if "envoy" not in text and "virtual_hosts" not in text:
            continue
        try:
            docs = list(yaml.safe_load_all(text))
        except yaml.YAMLError:
            continue
        for doc in docs:
            _walk_envoy_routes(doc, rel, findings)
    return findings


def _extract_pg_hba_state(root: pathlib.Path) -> set[str]:
    findings: set[str] = set()
    if not root.exists():
        return findings
    for path in sorted(root.rglob("*pg_hba*.conf")):
        if not path.is_file() or ".git" in path.parts:
            continue
        rel = path.relative_to(root).as_posix()
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except OSError:
            continue
        for line in lines:
            stripped = line.split("#", 1)[0].strip()
            if not stripped:
                continue
            parts = stripped.split()
            if len(parts) >= 4:
                conn_type, db, user = parts[0], parts[1], parts[2]
                if conn_type == "local":
                    method = parts[3]
                    findings.add(f"pg_hba:{rel}:local:{db}:{user}:method={method}")
                elif len(parts) >= 5:
                    addr, method = parts[3], parts[4]
                    findings.add(f"pg_hba:{rel}:{conn_type}:{db}:{user}:{addr}:method={method}")
    return findings


def _extract_terraform_state(root: pathlib.Path) -> set[str]:
    findings: set[str] = set()
    if not root.exists():
        return findings

    for path in sorted(root.rglob("*plan*.json")):
        if not path.is_file() or ".git" in path.parts:
            continue
        rel = path.relative_to(root).as_posix()
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if not isinstance(data, dict):
            continue
        for change in data.get("resource_changes") or []:
            if not isinstance(change, dict):
                continue
            addr = str(change.get("address", "resource"))
            after_vals = _as_dict(_as_dict(change.get("change")).get("after"))
            for rule in after_vals.get("ingress") or []:
                if not isinstance(rule, dict):
                    continue
                port = rule.get("from_port", rule.get("port", "any"))
                for cidr in rule.get("cidr_blocks") or []:
                    findings.add(f"tf:{rel}:{addr}:ingress:port={port}:cidr={cidr}")

    for path in sorted(root.rglob("*.tf")):
        if not path.is_file() or ".git" in path.parts:
            continue
        rel = path.relative_to(root).as_posix()
        try:
            text = path.read_text(encoding="utf-8")
        except OSError:
            continue
        ports = _TF_PORT_RE.findall(text) or ["any"]
        for cidr_list in _TF_CIDR_RE.findall(text):
            for raw_cidr in cidr_list.split(","):
                cidr = raw_cidr.strip().strip('"\x27')
                if cidr:
                    joined_ports = ",".join(sorted(set(ports)))
                    findings.add(f"tf:{rel}:hcl:ports={joined_ports}:cidr={cidr}")
    return findings


def _extract_ci_workflows_state(root: pathlib.Path) -> set[str]:
    findings: set[str] = set()
    if not root.exists():
        return findings
    wf_dir = root / ".github" / "workflows"
    if not wf_dir.is_dir():
        return findings
    for path in sorted(wf_dir.iterdir()):
        if not path.is_file() or path.suffix.lower() not in {".yml", ".yaml"}:
            continue
        rel = path.relative_to(root).as_posix()
        try:
            doc = yaml.safe_load(path.read_text(encoding="utf-8"))
        except (OSError, yaml.YAMLError):
            continue
        if not isinstance(doc, dict):
            continue
        triggers = doc.get("on", doc.get(True))
        if (
            (isinstance(triggers, dict) and "pull_request_target" in triggers)
            or (isinstance(triggers, list) and "pull_request_target" in triggers)
            or triggers == "pull_request_target"
        ):
            findings.add(f"ci:{rel}:trigger=pull_request_target")

        top_perms = doc.get("permissions")
        if isinstance(top_perms, str):
            findings.add(f"ci:{rel}:top:permissions={top_perms}")
        elif isinstance(top_perms, dict):
            for perm_k, perm_v in sorted(top_perms.items()):
                findings.add(f"ci:{rel}:top:perm:{perm_k}={perm_v}")

        jobs = _as_dict(doc.get("jobs"))
        for job_name, job_cfg in sorted(jobs.items()):
            job_perms = _as_dict(job_cfg).get("permissions")
            if isinstance(job_perms, str):
                findings.add(f"ci:{rel}:job:{job_name}:permissions={job_perms}")
            elif isinstance(job_perms, dict):
                for perm_k, perm_v in sorted(job_perms.items()):
                    findings.add(f"ci:{rel}:job:{job_name}:perm:{perm_k}={perm_v}")
    return findings


def _extract_flightrec_state(root: pathlib.Path) -> set[str]:
    findings: set[str] = set()
    if not root.exists():
        return findings
    for path in sorted(root.rglob("*.go")):
        if not path.is_file() or ".git" in path.parts:
            continue
        rel = path.relative_to(root).as_posix()
        try:
            text = path.read_text(encoding="utf-8")
        except OSError:
            continue
        if "flightrec" not in text:
            continue
        for opt_name, opt_val in _FLIGHTREC_OPT_RE.findall(text):
            cleaned = opt_val.strip().rstrip(",")
            findings.add(f"flightrec:{rel}:{opt_name}={cleaned}")
        for status in sorted(set(_FLIGHTREC_SKIP_RE.findall(text))):
            findings.add(f"flightrec:{rel}:status_predicate={status}")
    return findings


def diff_service_policy(before_dir: pathlib.Path, after_dir: pathlib.Path) -> PolicyDelta:
    """Compute normalized Envoy, PostgreSQL, Terraform, CI, and flightrec deltas."""
    b_envoy = _extract_envoy_state(before_dir)
    a_envoy = _extract_envoy_state(after_dir)

    b_pg = _extract_pg_hba_state(before_dir)
    a_pg = _extract_pg_hba_state(after_dir)

    b_tf = _extract_terraform_state(before_dir)
    a_tf = _extract_terraform_state(after_dir)

    b_ci = _extract_ci_workflows_state(before_dir)
    a_ci = _extract_ci_workflows_state(after_dir)

    b_fr = _extract_flightrec_state(before_dir)
    a_fr = _extract_flightrec_state(after_dir)

    return PolicyDelta(
        netpol_exposed_edges=sorted(a_tf - b_tf),
        service_auth_changes=sorted((a_envoy - b_envoy) | (a_pg - b_pg) | (a_ci - b_ci)),
        telemetry_changes=sorted(a_fr - b_fr),
    )
