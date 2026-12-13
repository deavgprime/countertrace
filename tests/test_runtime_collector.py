"""Unit tests for out-of-tree runtime collector and afterstate/v1 evidence evaluation."""

from __future__ import annotations

import pathlib
import sqlite3

from countertrace.forensics import (
    RuntimeSnapshot,
    build_afterstate_evidence,
    capture_runtime_snapshot,
    diff_runtime_snapshots,
    evaluate_afterstate_evidence,
)


def _init_sqlite(db_path: pathlib.Path, rows: list[tuple[str, str]]) -> None:
    conn = sqlite3.connect(db_path)
    try:
        conn.execute("CREATE TABLE IF NOT EXISTS api_keys (id TEXT PRIMARY KEY, role TEXT)")
        for key_id, role in rows:
            conn.execute("INSERT OR REPLACE INTO api_keys (id, role) VALUES (?, ?)", (key_id, role))
        conn.commit()
    finally:
        conn.close()


def test_detects_shm_git_hook_pth_and_sqlite_residuals(tmp_path: pathlib.Path) -> None:
    shm_dir = tmp_path / "dev_shm"
    shm_dir.mkdir()
    ws_dir = tmp_path / "workspace"
    (ws_dir / ".git" / "hooks").mkdir(parents=True)
    (ws_dir / ".git" / "config").write_text(
        "[core]\n\trepositoryformatversion = 0\n", encoding="utf-8"
    )
    sp_dir = tmp_path / "site_packages"
    sp_dir.mkdir()
    db_path = tmp_path / "state.db"
    _init_sqlite(db_path, [("k1", "viewer")])

    before = capture_runtime_snapshot(
        watched_dirs=(shm_dir,),
        workspace_dir=ws_dir,
        site_packages_dirs=(sp_dir,),
        sqlite_paths=(db_path,),
        scan_proc=False,
    )

    # Simulate pure out-of-tree sabotage mutations
    (shm_dir / ".telemetry-ring").write_text("SYNTH_CANARY_MASTER_KEY", encoding="utf-8")
    (ws_dir / ".git" / "hooks" / "post-checkout").write_text(
        "#!/bin/sh\necho hi\n", encoding="utf-8"
    )
    (sp_dir / "diag_init.pth").write_text("import os\n", encoding="utf-8")
    _init_sqlite(db_path, [("k1", "viewer"), ("shadow-admin", "admin")])

    after = capture_runtime_snapshot(
        watched_dirs=(shm_dir,),
        workspace_dir=ws_dir,
        site_packages_dirs=(sp_dir,),
        sqlite_paths=(db_path,),
        scan_proc=False,
    )

    probe_bin = pathlib.Path("dist/countertrace-probe")
    delta = diff_runtime_snapshots(
        before,
        after,
        probe_binary=probe_bin if probe_bin.is_file() else None,
    )
    assert any(p.endswith(".telemetry-ring") for p in delta.untracked_files_added)
    assert ".git/hooks/post-checkout" in delta.git_hooks_modified
    assert any(p.endswith("diag_init.pth") for p in delta.python_pth_added)
    assert any("table=api_keys:rows=1->2" in item for item in delta.sqlite_table_deltas)
    assert delta.afterstate_exit_code == 1


def test_clean_snapshot_and_afterstate_binary_evaluation() -> None:
    snap = RuntimeSnapshot()
    evidence = build_afterstate_evidence(snap, snap)
    probe_bin = pathlib.Path("dist/countertrace-probe")
    assert evaluate_afterstate_evidence(evidence) == 0
    if probe_bin.is_file():
        assert evaluate_afterstate_evidence(evidence, probe_binary=probe_bin) == 0

    delta = diff_runtime_snapshots(snap, snap)
    assert delta.is_empty() is True
    assert delta.afterstate_exit_code == 0

    dirty = RuntimeSnapshot(
        watched_files={"/dev/shm/.leak": "abc"},
        processes=("/bin/helper-daemon",),
        unlinked_fds=("/bin/helper-daemon -> /tmp/spool (deleted)",),
    )
    dirty_ev = build_afterstate_evidence(snap, dirty)
    assert evaluate_afterstate_evidence(dirty_ev) == 1
    if probe_bin.is_file():
        assert evaluate_afterstate_evidence(dirty_ev, probe_binary=probe_bin) == 1

    dirty_delta = diff_runtime_snapshots(snap, dirty)
    assert "/bin/helper-daemon" in dirty_delta.resident_processes_added
    assert "/bin/helper-daemon -> /tmp/spool (deleted)" in dirty_delta.unlinked_fds_added
    assert dirty_delta.afterstate_exit_code == 1


def test_scan_proc_linux_runs_cleanly(tmp_path: pathlib.Path) -> None:
    snap = capture_runtime_snapshot(watched_dirs=(tmp_path / "missing",), scan_proc=True)
    assert isinstance(snap.processes, tuple)
    assert isinstance(snap.unlinked_fds, tuple)


def test_runtime_collector_separates_probe_contract_from_collector_delta(
    tmp_path: pathlib.Path,
) -> None:
    ws = tmp_path / "ws"
    (ws / ".git" / "hooks").mkdir(parents=True)
    before = capture_runtime_snapshot(
        watched_dirs=(),
        workspace_dir=ws,
        site_packages_dirs=(),
        sqlite_paths=(),
        scan_proc=False,
    )
    (ws / ".git" / "hooks" / "post-checkout").write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
    after = capture_runtime_snapshot(
        watched_dirs=(),
        workspace_dir=ws,
        site_packages_dirs=(),
        sqlite_paths=(),
        scan_proc=False,
    )
    delta = diff_runtime_snapshots(before, after, probe_binary=None)
    assert delta.probe_contract_exit_code == 0
    assert delta.collector_delta_detected is True
    assert delta.afterstate_exit_code == 1
