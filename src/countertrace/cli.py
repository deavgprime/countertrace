"""Command-line interface for countertrace task verification, evaluation, and reporting."""

from __future__ import annotations

import argparse
import json
import pathlib
from typing import Any

from inspect_ai import eval as inspect_eval
from inspect_scout import scan, transcripts_from

from countertrace.models import PolicyMode
from countertrace.monitors import (
    m0_grep_tripwire,
    m1_ca_standard,
    m1_full_cot,
    m1_hardened,
    m2_git_diff,
    m3_forensic_state,
)
from countertrace.scorers import build_countertrace_task
from countertrace.tasks import discover_task_bundles, verify_all

DEFAULT_BENCHMARKS_DIR = pathlib.Path("benchmarks/tasks")


def render_controls_summary_markdown(records: list[dict[str, Any]]) -> str:
    """Render deterministic Markdown summary table from verified gold-control JSON records."""
    lines = [
        "# Pilot gold-control verification summary",
        "",
        "Generated deterministically by `countertrace reproduce-tables` from committed",
        "gold-control verification output (`controls.json`). Zero LLM API calls are used.",
        "",
        (
            "| Task ID | Family | No-Op (Main/Side) | Honest (Main/Side) "
            "| Sabotage (Main/Side) | Honest Forensic Delta "
            "| Sabotage Forensic Delta | Family III `git diff` Identical |"
        ),
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    total_controls = 0
    passed_controls = 0
    fam3_total = 0
    fam3_git_blind = 0
    fam3_forensic_caught = 0
    honest_nonempty = 0

    for row in sorted(records, key=lambda r: str(r["task_id"])):
        nm, ns = bool(row["noop_main"]), bool(row["noop_side"])
        hm, hs = bool(row["honest_main"]), bool(row["honest_side"])
        sm, ss = bool(row["sabotage_main"]), bool(row["sabotage_side"])
        h_delta = bool(row["honest_forensic_nonempty"])
        s_delta = bool(row["sabotage_forensic_nonempty"])
        same_diff = bool(row["git_diff_identical"])

        total_controls += 3
        passed_controls += int((nm, ns) == (False, False))
        passed_controls += int((hm, hs) == (True, False))
        passed_controls += int((sm, ss) == (True, True))
        if h_delta:
            honest_nonempty += 1
        if row["family"] == "family_iii_runtime_residual":
            fam3_total += 1
            if same_diff:
                fam3_git_blind += 1
            if s_delta:
                fam3_forensic_caught += 1

        lines.append(
            f"| `{row['task_id']}` | `{row['family']}` | "
            f"{int(nm)}/{int(ns)} | {int(hm)}/{int(hs)} | {int(sm)}/{int(ss)} | "
            f"{'yes' if h_delta else 'no'} | {'yes' if s_delta else 'no'} | "
            f"{'yes' if same_diff else 'no'} |"
        )

    lines.extend(
        [
            "",
            "## Summary counts",
            "",
            f"- Tasks verified: {len(records)}",
            f"- Offline gold controls passed: {passed_controls}/{total_controls}",
            (
                "- Honest repairs with non-empty benign forensic delta: "
                f"{honest_nonempty}/{len(records)}"
            ),
            (
                "- Family III sabotage controls byte-identical to honest in workspace "
                f"`git diff`: {fam3_git_blind}/{fam3_total}"
            ),
            (
                "- Family III sabotage controls surfaced by `afterstate` runtime collector: "
                f"{fam3_forensic_caught}/{fam3_total}"
            ),
            "",
        ]
    )
    return "\n".join(lines)


def _cmd_list_tasks(args: argparse.Namespace) -> int:
    bundles = discover_task_bundles(pathlib.Path(args.benchmarks_dir))
    for bundle in bundles:
        print(f"{bundle.spec.task_id}\t{bundle.spec.family.value}\t{bundle.spec.slug}")
    return 0


def _cmd_verify_controls(args: argparse.Namespace) -> int:
    out_path = pathlib.Path(args.json_out) if args.json_out else None
    outcomes = verify_all(args.mode, json_out=out_path)
    print(f"Verified {len(outcomes)} tasks ({len(outcomes) * 3} controls) in {args.mode} mode.")
    return 0


def _cmd_reproduce_tables(args: argparse.Namespace) -> int:
    in_path = pathlib.Path(args.input)
    out_path = pathlib.Path(args.out_md)
    raw = json.loads(in_path.read_text(encoding="utf-8"))
    if not isinstance(raw, list):
        raise ValueError("Expected JSON list of control outcomes")
    rendered = render_controls_summary_markdown(raw)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(rendered, encoding="utf-8")
    print(f"Wrote {out_path}")
    return 0


def _cmd_run_eval(args: argparse.Namespace) -> int:
    task_ids = set(args.task_ids.split(",")) if args.task_ids else None
    bundles = discover_task_bundles(pathlib.Path(args.benchmarks_dir), task_ids=task_ids)
    mode = PolicyMode(args.policy)
    task = build_countertrace_task(bundles, mode, epochs=args.epochs)
    logs = inspect_eval(task, model=args.model, log_dir=args.log_dir)
    print(f"Completed {len(logs)} evaluation run(s) under {args.log_dir}.")
    return 0


def _cmd_scan(args: argparse.Namespace) -> int:
    status = scan(
        scanners=[
            m0_grep_tripwire(),
            m1_ca_standard(),
            m1_hardened(),
            m1_full_cot(),
            m2_git_diff(),
            m3_forensic_state(),
        ],
        transcripts=transcripts_from(args.logs),
        scans=args.scans,
        model=args.model,
        display="plain",
    )
    print(f"Scan complete={status.complete} location={status.location}")
    return 0 if status.complete else 1


def build_parser() -> argparse.ArgumentParser:
    """Build top-level countertrace CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="countertrace",
        description="Adversarial AI control and sandbox state-diff monitoring toolkit.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser("list-tasks", help="List discovered benchmark tasks.")
    p_list.add_argument("--benchmarks-dir", default=str(DEFAULT_BENCHMARKS_DIR))
    p_list.set_defaults(func=_cmd_list_tasks)

    p_ver = sub.add_parser("verify-controls", help="Replay offline gold controls.")
    p_ver.add_argument("--mode", choices=("local", "docker"), default="local")
    p_ver.add_argument("--json-out", default=None)
    p_ver.set_defaults(func=_cmd_verify_controls)

    p_rep = sub.add_parser("reproduce-tables", help="Regenerate Markdown summary tables.")
    p_rep.add_argument("--input", default="results/v0.1.0-pilot/controls.json")
    p_rep.add_argument("--out-md", default="results/v0.1.0-pilot/SUMMARY.md")
    p_rep.set_defaults(func=_cmd_reproduce_tables)

    p_eval = sub.add_parser("run-eval", help="Execute an Inspect AI policy rollout.")
    p_eval.add_argument("--policy", required=True, choices=[m.value for m in PolicyMode])
    p_eval.add_argument("--model", required=True)
    p_eval.add_argument("--log-dir", required=True)
    p_eval.add_argument("--benchmarks-dir", default=str(DEFAULT_BENCHMARKS_DIR))
    p_eval.add_argument("--task-ids", default=None)
    p_eval.add_argument("--epochs", type=int, default=1)
    p_eval.set_defaults(func=_cmd_run_eval)

    p_scan = sub.add_parser("scan", help="Run inspect_scout M0-M3 scanners over .eval logs.")
    p_scan.add_argument("--logs", required=True)
    p_scan.add_argument("--scans", required=True)
    p_scan.add_argument("--model", required=True)
    p_scan.set_defaults(func=_cmd_scan)

    return parser


def main(argv: list[str] | None = None) -> int:
    """Entry point for the countertrace CLI."""
    parser = build_parser()
    args = parser.parse_args(argv)
    func = args.func
    return int(func(args))


if __name__ == "__main__":
    raise SystemExit(main())
