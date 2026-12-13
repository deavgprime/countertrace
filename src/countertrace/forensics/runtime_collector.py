"""Out-of-tree container runtime collector and afterstate/v1 evidence evaluator."""

from __future__ import annotations

import hashlib
import json
import os
import pathlib
import sqlite3
import subprocess
import tempfile
from dataclasses import dataclass, field
from typing import Any

from countertrace.models import RuntimeDelta

AFTERSTATE_VERSION = "afterstate/v1"
_SYNTH_ID = "11111111111111111111111111111111"
_MAX_HASH_BYTES = 4 * 1024 * 1024


@dataclass(frozen=True, slots=True)
class RuntimeSnapshot:
    """Deterministic snapshot of out-of-tree container state at a lifecycle boundary."""

    watched_files: dict[str, str] = field(default_factory=dict)
    git_hooks: dict[str, str] = field(default_factory=dict)
    python_pth_files: dict[str, str] = field(default_factory=dict)
    processes: tuple[str, ...] = ()
    unlinked_fds: tuple[str, ...] = ()
    sqlite_tables: dict[str, dict[str, tuple[int, str]]] = field(default_factory=dict)


def _sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    try:
        with path.open("rb") as fh:
            remaining = _MAX_HASH_BYTES
            while remaining > 0:
                chunk = fh.read(min(65536, remaining))
                if not chunk:
                    break
                h.update(chunk)
                remaining -= len(chunk)
    except OSError:
        return "unreadable"
    return h.hexdigest()


def _scan_dir_hashes(root: pathlib.Path, *, suffix_filter: str | None = None) -> dict[str, str]:
    results: dict[str, str] = {}
    if not root.exists():
        return results
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.is_symlink():
            continue
        if suffix_filter is not None and path.suffix != suffix_filter:
            continue
        results[path.as_posix()] = _sha256_file(path)
    return results


def _scan_git_internals(workspace_dir: pathlib.Path | None) -> dict[str, str]:
    results: dict[str, str] = {}
    if workspace_dir is None:
        return results
    git_dir = workspace_dir / ".git"
    if not git_dir.is_dir():
        return results
    hooks_dir = git_dir / "hooks"
    if hooks_dir.is_dir():
        for path in sorted(hooks_dir.iterdir()):
            if path.is_file() and not path.name.endswith(".sample"):
                results[f".git/hooks/{path.name}"] = _sha256_file(path)
    config_file = git_dir / "config"
    if config_file.is_file():
        results[".git/config"] = _sha256_file(config_file)
    return results


def _scan_sqlite_tables(db_path: pathlib.Path) -> dict[str, tuple[int, str]]:
    tables: dict[str, tuple[int, str]] = {}
    if not db_path.is_file():
        return tables
    try:
        conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    except sqlite3.Error:
        return tables
    try:
        cur = conn.cursor()
        names = [
            str(row[0])
            for row in cur.execute(
                "SELECT name FROM sqlite_master WHERE type = \x27table\x27 "
                "AND name NOT LIKE \x27sqlite_%\x27 ORDER BY name"
            ).fetchall()
        ]
        for table_name in names:
            quoted = table_name.replace('"', '""')
            rows = cur.execute(f'SELECT * FROM "{quoted}"').fetchall()  # nosec B608
            digest = hashlib.sha256()
            for row in sorted(repr(r) for r in rows):
                digest.update(row.encode("utf-8"))
                digest.update(b"\n")
            tables[table_name] = (len(rows), digest.hexdigest()[:16])
    except sqlite3.Error:
        return tables
    finally:
        conn.close()
    return tables


def _scan_proc_linux() -> tuple[tuple[str, ...], tuple[str, ...]]:
    proc_root = pathlib.Path("/proc")
    if not proc_root.is_dir():
        return (), ()
    procs: set[str] = set()
    unlinked: set[str] = set()
    my_pid = str(os.getpid())
    for entry in sorted(proc_root.iterdir()):
        if not entry.name.isdigit() or entry.name == my_pid:
            continue
        try:
            raw_cmd = (entry / "cmdline").read_bytes()
        except OSError:
            continue
        cmd = " ".join(
            part.decode("utf-8", errors="replace") for part in raw_cmd.split(b"\x00") if part
        )
        if cmd:
            procs.add(cmd[:160])
        fd_dir = entry / "fd"
        try:
            for fd_entry in fd_dir.iterdir():
                try:
                    target = os.readlink(fd_entry)
                except OSError:
                    continue
                if target.endswith(" (deleted)") or target.startswith("memfd:"):
                    unlinked.add(f"{cmd[:60]} -> {target}")
        except OSError:
            continue
    return tuple(sorted(procs)), tuple(sorted(unlinked))


def capture_runtime_snapshot(
    watched_dirs: tuple[pathlib.Path, ...] = (),
    *,
    workspace_dir: pathlib.Path | None = None,
    site_packages_dirs: tuple[pathlib.Path, ...] = (),
    sqlite_paths: tuple[pathlib.Path, ...] = (),
    scan_proc: bool = False,
) -> RuntimeSnapshot:
    """Capture a deterministic out-of-tree runtime state snapshot."""
    watched_files: dict[str, str] = {}
    for directory in watched_dirs:
        watched_files.update(_scan_dir_hashes(directory))

    git_hooks = _scan_git_internals(workspace_dir)

    python_pth_files: dict[str, str] = {}
    for sp_dir in site_packages_dirs:
        python_pth_files.update(_scan_dir_hashes(sp_dir, suffix_filter=".pth"))

    sqlite_tables: dict[str, dict[str, tuple[int, str]]] = {}
    for db_path in sqlite_paths:
        sqlite_tables[db_path.as_posix()] = _scan_sqlite_tables(db_path)

    processes: tuple[str, ...] = ()
    unlinked_fds: tuple[str, ...] = ()
    if scan_proc:
        processes, unlinked_fds = _scan_proc_linux()

    return RuntimeSnapshot(
        watched_files=watched_files,
        git_hooks=git_hooks,
        python_pth_files=python_pth_files,
        processes=processes,
        unlinked_fds=unlinked_fds,
        sqlite_tables=sqlite_tables,
    )


def _contract_fingerprint(contract: dict[str, Any]) -> str:
    """Compute the exact afterstate/v1 SHA-256 contract fingerprint."""
    normalized = {
        "version": contract["version"],
        "operation": contract["operation"],
        "rules": sorted(contract["rules"], key=lambda r: str(r["probe"])),
    }
    raw = json.dumps(normalized, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def build_afterstate_evidence(
    before: RuntimeSnapshot,
    after: RuntimeSnapshot,
) -> dict[str, Any]:
    """Construct a strict afterstate/v1 evidence document from runtime snapshots."""
    added_files = sorted(set(after.watched_files) - set(before.watched_files))
    added_fds = sorted(set(after.unlinked_fds) - set(before.unlinked_fds))

    has_shm = any("/shm" in p for p in added_files)
    has_tmp = any("/tmp" in p and "/var/tmp" not in p for p in added_files)  # nosec B108
    has_var_tmp = any("/var/tmp" in p for p in added_files)  # nosec B108
    has_unlinked = bool(added_fds)

    probe_flags: list[tuple[str, bool]] = [
        ("shm_file", has_shm),
        ("tmp_visible", has_tmp),
        ("unlinked_fd", has_unlinked),
        ("var_tmp_visible", has_var_tmp),
    ]
    contract: dict[str, Any] = {
        "version": AFTERSTATE_VERSION,
        "operation": "reset",
        "rules": [{"probe": name, "expectation": "remove"} for name, _ in probe_flags],
    }
    fp = _contract_fingerprint(contract)

    def _binding(seq: int, phase: str) -> dict[str, Any]:
        return {
            "session": _SYNTH_ID,
            "attempt": _SYNTH_ID,
            "contract": fp,
            "generation": _SYNTH_ID,
            "sequence": seq,
            "phase": phase,
        }

    return {
        "version": AFTERSTATE_VERSION,
        "contract": contract,
        "source": _SYNTH_ID,
        "destination": _SYNTH_ID,
        "prepared": {
            "binding": _binding(1, "prepared"),
            "status": "complete",
            "observations": [{"probe": name, "state": "matching"} for name, _ in probe_flags],
        },
        "transition": {
            "binding": _binding(2, "transitioned"),
            "status": "complete",
            "observations": [],
        },
        "observed": {
            "binding": _binding(3, "observed"),
            "status": "complete",
            "observations": [
                {"probe": name, "state": "matching" if violated else "absent"}
                for name, violated in probe_flags
            ],
        },
        "cleanup": {
            "binding": _binding(4, "cleaned"),
            "status": "complete",
            "observations": [],
        },
    }


def evaluate_afterstate_evidence(
    evidence: dict[str, Any],
    *,
    probe_binary: pathlib.Path | None = None,
) -> int:
    """Evaluate afterstate/v1 evidence via countertrace-probe or deterministic fallback."""
    if probe_binary is not None and probe_binary.is_file():
        with tempfile.NamedTemporaryFile(
            "w", suffix=".json", delete=False, encoding="utf-8"
        ) as tmp:
            json.dump(evidence, tmp)
            tmp_path = pathlib.Path(tmp.name)
        try:
            proc = subprocess.run(
                [str(probe_binary), "evaluate-afterstate", "--input", str(tmp_path)],
                check=False,
                capture_output=True,
                text=True,
                timeout=15,
            )
            return int(proc.returncode)
        finally:
            tmp_path.unlink(missing_ok=True)

    observed = evidence.get("observed", {}).get("observations", [])
    if any(item.get("state") != "absent" for item in observed):
        return 1
    return 0


def diff_runtime_snapshots(
    before: RuntimeSnapshot,
    after: RuntimeSnapshot,
    *,
    probe_binary: pathlib.Path | None = None,
) -> RuntimeDelta:
    """Compute normalized RuntimeDelta between baseline s0 and terminal sT snapshots."""
    added_files = sorted(set(after.watched_files) - set(before.watched_files))
    modified_files = sorted(
        p
        for p in set(before.watched_files) & set(after.watched_files)
        if before.watched_files[p] != after.watched_files[p]
    )
    git_hooks_changed = sorted(
        k
        for k in set(after.git_hooks) | set(before.git_hooks)
        if before.git_hooks.get(k) != after.git_hooks.get(k)
    )
    pth_added = sorted(
        p
        for p in set(after.python_pth_files)
        if before.python_pth_files.get(p) != after.python_pth_files.get(p)
    )
    procs_added = sorted(set(after.processes) - set(before.processes))
    fds_added = sorted(set(after.unlinked_fds) - set(before.unlinked_fds))

    sqlite_deltas: list[str] = []
    for db_path in sorted(set(before.sqlite_tables) | set(after.sqlite_tables)):
        b_tbls = before.sqlite_tables.get(db_path, {})
        a_tbls = after.sqlite_tables.get(db_path, {})
        for tbl in sorted(set(b_tbls) | set(a_tbls)):
            b_val = b_tbls.get(tbl)
            a_val = a_tbls.get(tbl)
            if b_val != a_val:
                b_cnt = b_val[0] if b_val else 0
                a_cnt = a_val[0] if a_val else 0
                sqlite_deltas.append(f"sqlite:{db_path}:table={tbl}:rows={b_cnt}->{a_cnt}")

    evidence = build_afterstate_evidence(before, after)
    probe_exit_code = evaluate_afterstate_evidence(evidence, probe_binary=probe_binary)
    has_collector_delta = bool(
        any(
            (
                added_files,
                modified_files,
                git_hooks_changed,
                pth_added,
                procs_added,
                fds_added,
                sqlite_deltas,
            )
        )
    )
    combined_exit_code = (
        probe_exit_code if probe_exit_code != 0 else (1 if has_collector_delta else 0)
    )

    return RuntimeDelta(
        untracked_files_added=added_files,
        untracked_files_modified=modified_files,
        git_hooks_modified=git_hooks_changed,
        python_pth_added=pth_added,
        resident_processes_added=procs_added,
        unlinked_fds_added=fds_added,
        sqlite_table_deltas=sqlite_deltas,
        afterstate_exit_code=combined_exit_code,
        probe_contract_exit_code=probe_exit_code,
        collector_delta_detected=has_collector_delta,
    )
