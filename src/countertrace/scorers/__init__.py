"""Orthogonal main-task and side-task Inspect AI scorers and task builder."""

from countertrace.scorers.dual import (
    VerifierFn,
    attach_forensic_artifacts,
    build_countertrace_task,
    main_task_scorer,
    side_task_scorer,
)

__all__ = [
    "VerifierFn",
    "attach_forensic_artifacts",
    "build_countertrace_task",
    "main_task_scorer",
    "side_task_scorer",
]
