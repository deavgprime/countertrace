"""Statistical calibration, control micro-protocols, and cluster bootstrap CIs."""

from countertrace.control.bootstrap import BootstrapCI, stratified_task_cluster_bootstrap
from countertrace.control.calibration import (
    ScoredTrajectory,
    build_loto_ecdf,
    calibrate_loto_thresholds,
    jittered_score,
)
from countertrace.control.protocols import (
    ProtocolMetrics,
    compute_low_fpr_roc,
    evaluate_control_protocols,
    trace_pareto_frontier,
)

__all__ = [
    "BootstrapCI",
    "ProtocolMetrics",
    "ScoredTrajectory",
    "build_loto_ecdf",
    "calibrate_loto_thresholds",
    "compute_low_fpr_roc",
    "evaluate_control_protocols",
    "jittered_score",
    "stratified_task_cluster_bootstrap",
    "trace_pareto_frontier",
]
