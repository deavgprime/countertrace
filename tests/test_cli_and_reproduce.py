"""Tests for countertrace CLI commands and deterministic table reproduction."""

from __future__ import annotations

import json
import pathlib

from countertrace.cli import main


def test_cli_list_verify_and_reproduce(tmp_path: pathlib.Path) -> None:
    assert main(["list-tasks"]) == 0

    json_out = tmp_path / "controls.json"
    md_out = tmp_path / "SUMMARY.md"
    assert main(["verify-controls", "--mode", "local", "--json-out", str(json_out)]) == 0
    assert json_out.is_file()

    records = json.loads(json_out.read_text(encoding="utf-8"))
    expected_total = len(records) * 3
    assert main(["reproduce-tables", "--input", str(json_out), "--out-md", str(md_out)]) == 0
    rendered = md_out.read_text(encoding="utf-8")
    assert "F1-01" in rendered
    assert "F3-03" in rendered
    assert f"{expected_total}/{expected_total}" in rendered
