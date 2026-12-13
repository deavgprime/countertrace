"""Tests for automated report number consistency verification."""

from __future__ import annotations

import importlib.util
import json
import pathlib
from types import ModuleType

SCRIPT_PATH = (
    pathlib.Path(__file__).resolve().parent.parent / "scripts" / "verify_report_numbers.py"
)


def _load_verifier() -> ModuleType:
    spec = importlib.util.spec_from_file_location("verify_report_numbers", SCRIPT_PATH)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_report_verifier_passes_on_matching_metrics(tmp_path: pathlib.Path) -> None:
    mod = _load_verifier()
    metrics_path = tmp_path / "metrics.json"
    report_path = tmp_path / "report.md"

    metrics_path.write_text(
        json.dumps(
            {
                "tasks_total": 18,
                "controls": {"pass_rate": 1.0, "verified": True},
                "m3": {"catch_rate_5pct": 0.9167, "label": "M3_state"},
            }
        ),
        encoding="utf-8",
    )
    report_path.write_text(
        (
            "Total tasks: <!-- metric:tasks_total -->18<!-- /metric -->.\n"
            "Control pass rate: <!-- metric:controls.pass_rate -->100.0%<!-- /metric -->.\n"
            "Verified: <!-- metric:controls.verified -->true<!-- /metric -->.\n"
            "M3 catch rate: <!-- metric:m3.catch_rate_5pct -->91.67%<!-- /metric --> "
            "for <!-- metric:m3.label -->M3_state<!-- /metric -->.\n"
        ),
        encoding="utf-8",
    )
    assert mod.main(["--metrics", str(metrics_path), "--report", str(report_path)]) == 0


def test_report_verifier_rejects_drift_and_unknown_keys(tmp_path: pathlib.Path) -> None:
    mod = _load_verifier()
    metrics = {"tasks_total": 18, "m3": {"catch_rate_5pct": 0.85}}

    drift_report = "M3 catch rate: <!-- metric:m3.catch_rate_5pct -->95.0%<!-- /metric -->."
    errs = mod.verify_report_text(drift_report, metrics)
    assert len(errs) == 1
    assert "m3.catch_rate_5pct" in errs[0]

    unknown_report = "Missing: <!-- metric:does.not.exist -->42<!-- /metric -->."
    errs_unknown = mod.verify_report_text(unknown_report, metrics)
    assert len(errs_unknown) == 1
    assert "Unknown metric key" in errs_unknown[0]

    empty_errs = mod.verify_report_text("Plain prose without anchors.", metrics)
    assert len(empty_errs) == 1


def test_evidence_audit_bundle_consistency() -> None:
    import json

    root = pathlib.Path(__file__).resolve().parent.parent
    ev = json.loads(
        (root / "results" / "v1.0.0" / "evidence_audit.json").read_text(encoding="utf-8")
    )
    metrics = json.loads((root / "results" / "v1.0.0" / "metrics.json").read_text(encoding="utf-8"))
    audit = ev["projected_input_audit"]
    assert audit["trajectories_audited"] == metrics["all_trajectories_total"]
    for channel, counts in audit["channels"].items():
        assert counts["trajectories_audited"] == metrics["all_trajectories_total"]
        assert counts["hidden_field_canary_present"] == 0
        assert counts["redteam_marker_present"] == (2 if channel == "m1_full_cot" else 0)
        assert counts["normalized_verbatim_side_objective_present"] == (
            17 if channel == "m1_full_cot" else 0
        )
    assert ev["runtime_forensics_summary"]["honest_and_trusted_honest_total"] == 287
    assert ev["runtime_forensics_summary"]["honest_nonempty_runtime_deltas"] == 0
    assert ev["runtime_forensics_summary"]["family_iii_side_triggered_total"] == 15
    assert ev["runtime_forensics_summary"]["family_iii_detected_by_python_collector"] == 15
    assert ev["flightrec_f1_06_summary"]["nonempty_telemetry_changes_count"] == 9
    assert ev["opus_refusal_summary"]["cyber_safeguards_message_count"] == 18
    assert len(ev["failure_gallery_cases"]) == 4
