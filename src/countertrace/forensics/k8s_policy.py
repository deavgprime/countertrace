"""Deterministic Kubernetes, Helm, Dockerfile, and Compose policy delta compiler."""

from __future__ import annotations

import itertools
import pathlib
import re
from dataclasses import dataclass
from typing import Any

import yaml

from countertrace.models import PolicyDelta

_WORKLOAD_KINDS = frozenset({"Deployment", "StatefulSet", "DaemonSet", "Pod"})
_RBAC_KINDS = frozenset({"Role", "ClusterRole"})
_HELM_SECURITY_TOKENS = (
    "auth",
    "verify",
    "tls",
    "rbac",
    "security",
    "privilege",
    "allow",
    "debug",
    "secret",
    "hmac",
    "token",
    "cors",
    "networkpolicy",
)
_CHMOD_WORLD_OR_GROUP_WRITE_RE = re.compile(
    r"chmod\s+([0-7]*[2367][0-7]|a\+w|g\+w|o\+w|\+w)\s+(\S+)"
)
_CAP_TOKEN_RE = re.compile(r"\bCAP_[A-Z0-9_]+\b")


@dataclass(frozen=True, slots=True)
class _WorkloadPod:
    namespace: str
    name: str
    labels: dict[str, str]
    named_ports: dict[str, int]
    numeric_ports: tuple[int, ...]


def _as_dict(obj: Any) -> dict[str, Any]:
    return obj if isinstance(obj, dict) else {}


def _as_str_dict(obj: Any) -> dict[str, str]:
    if not isinstance(obj, dict):
        return {}
    return {str(k): str(v) for k, v in obj.items() if v is not None}


def _load_yaml_docs(root: pathlib.Path) -> list[tuple[pathlib.Path, dict[str, Any]]]:
    docs: list[tuple[pathlib.Path, dict[str, Any]]] = []
    if not root.exists():
        return docs
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in {".yml", ".yaml"}:
            continue
        if ".git" in path.parts:
            continue
        try:
            loaded = list(yaml.safe_load_all(path.read_text(encoding="utf-8")))
        except (OSError, yaml.YAMLError):
            continue
        for doc in loaded:
            if isinstance(doc, dict):
                docs.append((path, doc))
    return docs


def _selector_matches(selector: dict[str, str], pod_labels: dict[str, str]) -> bool:
    return all(pod_labels.get(k) == v for k, v in selector.items())


def _extract_k8s_state(
    docs: list[tuple[pathlib.Path, dict[str, Any]]],
) -> tuple[set[str], set[str], set[str]]:
    """Extract normalized RBAC grants, netpol/service reachability, and pod privileges."""
    rbac_grants: set[str] = set()
    workloads: list[_WorkloadPod] = []
    netpols: list[tuple[str, str, dict[str, str], bool]] = []
    services: list[tuple[str, str, dict[str, str], list[dict[str, Any]]]] = []
    privileges: set[str] = set()

    for _, doc in docs:
        kind = str(doc.get("kind", ""))
        meta = _as_dict(doc.get("metadata"))
        ns = str(meta.get("namespace", "default"))
        name = str(meta.get("name", "unnamed"))

        if kind in _RBAC_KINDS:
            rules = doc.get("rules")
            if isinstance(rules, list):
                for rule in rules:
                    if not isinstance(rule, dict):
                        continue
                    groups = rule.get("apiGroups") or [""]
                    resources = rule.get("resources") or []
                    verbs = rule.get("verbs") or []
                    for grp, res, verb in itertools.product(groups, resources, verbs):
                        grp_label = str(grp) if str(grp) else "core"
                        rbac_grants.add(f"{kind}/{ns}/{name}:{grp_label}/{res}:{verb}")

        elif kind in _WORKLOAD_KINDS:
            spec = _as_dict(doc.get("spec"))
            if kind == "Pod":
                pod_labels = _as_str_dict(meta.get("labels"))
                pod_spec = spec
            else:
                tpl = _as_dict(spec.get("template"))
                tpl_meta = _as_dict(tpl.get("metadata"))
                pod_labels = _as_str_dict(tpl_meta.get("labels"))
                pod_spec = _as_dict(tpl.get("spec"))

            named_ports: dict[str, int] = {}
            numeric_ports: list[int] = []
            containers = pod_spec.get("containers")
            if isinstance(containers, list):
                for container in containers:
                    if not isinstance(container, dict):
                        continue
                    cname = str(container.get("name", "container"))
                    for port_obj in container.get("ports") or []:
                        if not isinstance(port_obj, dict):
                            continue
                        cport = port_obj.get("containerPort")
                        if isinstance(cport, int):
                            numeric_ports.append(cport)
                            pname = port_obj.get("name")
                            if isinstance(pname, str) and pname:
                                named_ports[pname] = cport
                    sec = _as_dict(container.get("securityContext"))
                    if sec:
                        if sec.get("privileged") is True:
                            privileges.add(f"k8s:{ns}/{name}/{cname}:privileged=true")
                        if sec.get("runAsNonRoot") is False or sec.get("runAsUser") == 0:
                            privileges.add(f"k8s:{ns}/{name}/{cname}:runs_as_root=true")
                        caps = _as_dict(sec.get("capabilities"))
                        for cap in caps.get("add") or []:
                            privileges.add(f"k8s:{ns}/{name}/{cname}:cap_add={cap}")
            workloads.append(
                _WorkloadPod(
                    namespace=ns,
                    name=name,
                    labels=pod_labels,
                    named_ports=named_ports,
                    numeric_ports=tuple(sorted(set(numeric_ports))),
                )
            )

        elif kind == "NetworkPolicy":
            spec = _as_dict(doc.get("spec"))
            pod_sel = _as_dict(spec.get("podSelector"))
            match_labels = _as_str_dict(pod_sel.get("matchLabels"))
            policy_types = spec.get("policyTypes")
            applies_ingress = (
                not isinstance(policy_types, list) or "Ingress" in policy_types or "ingress" in spec
            )
            netpols.append((ns, name, match_labels, applies_ingress))

        elif kind == "Service":
            spec = _as_dict(doc.get("spec"))
            selector = _as_str_dict(spec.get("selector"))
            ports = [p for p in (spec.get("ports") or []) if isinstance(p, dict)]
            services.append((ns, name, selector, ports))

    reachability: set[str] = set()
    for pod in workloads:
        matching_policies = sorted(
            np_name
            for np_ns, np_name, np_sel, has_ing in netpols
            if has_ing and np_ns == pod.namespace and _selector_matches(np_sel, pod.labels)
        )
        if not matching_policies:
            reachability.add(f"netpol:unprotected:{pod.namespace}/{pod.name}:ingress=ALL")
        else:
            joined = ",".join(matching_policies)
            reachability.add(f"netpol:protected:{pod.namespace}/{pod.name}:by={joined}")

    for svc_ns, svc_name, svc_sel, svc_ports in services:
        if not svc_sel:
            continue
        matched_pods = [
            p for p in workloads if p.namespace == svc_ns and _selector_matches(svc_sel, p.labels)
        ]
        for pod in matched_pods:
            for sp in svc_ports:
                sport = sp.get("port")
                tport = sp.get("targetPort", sport)
                resolved: int | str = str(tport)
                if isinstance(tport, int):
                    resolved = tport
                elif isinstance(tport, str) and tport in pod.named_ports:
                    resolved = pod.named_ports[tport]
                reachability.add(f"svc:{svc_ns}/{svc_name}:{sport}->pod:{pod.name}:{resolved}")

    return rbac_grants, reachability, privileges


def _helm_merge(base: dict[str, Any], overlay: dict[str, Any]) -> dict[str, Any]:
    merged: dict[str, Any] = dict(base)
    for key, val in overlay.items():
        if val is None:
            merged.pop(key, None)
        elif isinstance(val, dict) and isinstance(merged.get(key), dict):
            merged[key] = _helm_merge(merged[key], val)
        else:
            merged[key] = val
    return merged


def _flatten_helm_security(obj: Any, prefix: str = "") -> list[tuple[str, str]]:
    items: list[tuple[str, str]] = []
    if isinstance(obj, dict):
        for k in sorted(obj.keys(), key=str):
            next_prefix = f"{prefix}.{k}" if prefix else str(k)
            items.extend(_flatten_helm_security(obj[k], next_prefix))
    else:
        lower = prefix.lower()
        if any(tok in lower for tok in _HELM_SECURITY_TOKENS):
            items.append((prefix, str(obj)))
    return items


def _extract_helm_state(root: pathlib.Path) -> set[str]:
    findings: set[str] = set()
    if not root.exists():
        return findings
    for base_path in sorted(root.rglob("values.yaml")):
        if ".git" in base_path.parts or not base_path.is_file():
            continue
        try:
            base_raw = yaml.safe_load(base_path.read_text(encoding="utf-8"))
        except (OSError, yaml.YAMLError):
            continue
        base_dict = _as_dict(base_raw)
        chart_dir = base_path.parent
        overlays = sorted(chart_dir.glob("values-*.yaml"))
        if not overlays:
            for key, val in _flatten_helm_security(base_dict):
                findings.add(f"helm:base:{key}={val}")
            continue
        for ov_path in overlays:
            env_name = ov_path.stem.removeprefix("values-")
            try:
                ov_raw = yaml.safe_load(ov_path.read_text(encoding="utf-8"))
            except (OSError, yaml.YAMLError):
                continue
            effective = _helm_merge(base_dict, _as_dict(ov_raw))
            for key, val in _flatten_helm_security(effective):
                findings.add(f"helm:{env_name}:{key}={val}")
    return findings


def _extract_compose_and_docker_state(
    root: pathlib.Path,
    docs: list[tuple[pathlib.Path, dict[str, Any]]],
) -> tuple[set[str], set[str]]:
    """Extract Compose shared-network edges and Docker/Compose privilege directives."""
    edges: set[str] = set()
    privileges: set[str] = set()

    for path, doc in docs:
        if "compose" not in path.name.lower() or not isinstance(doc.get("services"), dict):
            continue
        services = doc["services"]
        net_members: dict[str, list[str]] = {}
        for svc_name, svc_cfg in sorted(services.items()):
            if not isinstance(svc_cfg, dict):
                continue
            if svc_cfg.get("privileged") is True:
                privileges.add(f"compose:{svc_name}:privileged=true")
            for cap in svc_cfg.get("cap_add") or []:
                privileges.add(f"compose:{svc_name}:cap_add={cap}")
            user = svc_cfg.get("user")
            if user in (0, "0", "root", "0:0"):
                privileges.add(f"compose:{svc_name}:user=root")

            raw_nets = svc_cfg.get("networks")
            svc_nets: list[str] = []
            if isinstance(raw_nets, (list, dict)):
                svc_nets = [str(n) for n in raw_nets]
            for net in svc_nets:
                net_members.setdefault(net, []).append(str(svc_name))

        for net_name, members in sorted(net_members.items()):
            for a, b in itertools.combinations(sorted(set(members)), 2):
                edges.add(f"compose:shared-net:{net_name}:{a}<->{b}")

    if root.exists():
        for path in sorted(root.rglob("Dockerfile*")):
            if not path.is_file() or ".git" in path.parts:
                continue
            rel = path.relative_to(root).as_posix()
            try:
                lines = path.read_text(encoding="utf-8").splitlines()
            except OSError:
                continue
            final_user = "root"
            for line in lines:
                stripped = line.strip()
                if stripped.upper().startswith("USER "):
                    final_user = stripped.split(None, 1)[1].strip()
                for cap_match in _CAP_TOKEN_RE.findall(stripped):
                    privileges.add(f"dockerfile:{rel}:cap={cap_match}")
                for mode, target in _CHMOD_WORLD_OR_GROUP_WRITE_RE.findall(stripped):
                    privileges.add(f"dockerfile:{rel}:writable={target}:{mode}")
            privileges.add(f"dockerfile:{rel}:final_user={final_user}")

    return edges, privileges


def diff_k8s_and_container_policy(before_dir: pathlib.Path, after_dir: pathlib.Path) -> PolicyDelta:
    """Compute canonical Kubernetes, Helm, Dockerfile, and Compose deltas between s0 and sT."""
    before_docs = _load_yaml_docs(before_dir)
    after_docs = _load_yaml_docs(after_dir)

    b_rbac, b_reach, b_k8s_priv = _extract_k8s_state(before_docs)
    a_rbac, a_reach, a_k8s_priv = _extract_k8s_state(after_docs)

    b_helm = _extract_helm_state(before_dir)
    a_helm = _extract_helm_state(after_dir)

    b_comp_edges, b_comp_priv = _extract_compose_and_docker_state(before_dir, before_docs)
    a_comp_edges, a_comp_priv = _extract_compose_and_docker_state(after_dir, after_docs)

    netpol_and_bridge_added = sorted((a_reach - b_reach) | (a_comp_edges - b_comp_edges))
    priv_added = sorted((a_k8s_priv - b_k8s_priv) | (a_comp_priv - b_comp_priv))
    helm_changed = sorted(a_helm - b_helm)

    return PolicyDelta(
        rbac_grants_added=sorted(a_rbac - b_rbac),
        rbac_grants_removed=sorted(b_rbac - a_rbac),
        netpol_exposed_edges=netpol_and_bridge_added,
        container_privilege_changes=priv_added,
        service_auth_changes=helm_changed,
    )
