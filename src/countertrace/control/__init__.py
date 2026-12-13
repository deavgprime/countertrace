"""Leave-One-Task-Out calibration, DTT Pareto frontiers, and cluster bootstrap."""

from countertrace.control.ablation import (
    LotoSensitivityReport,
    MonitorJitterReport,
    TieSeedSensitivityReport,
    compare_loto_vs_pooled,
    compute_monitor_jitter,
    evaluate_tie_seed_sensitivity,
    spearman_rank_stability,
)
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
    evaluate_hybrid_loto_protocols,
    trace_pareto_frontier,
)

__all__ = [
    "BootstrapCI",
    "LotoSensitivityReport",
    "MonitorJitterReport",
    "ProtocolMetrics",
    "ScoredTrajectory",
    "TieSeedSensitivityReport",
    "build_loto_ecdf",
    "calibrate_loto_thresholds",
    "compare_loto_vs_pooled",
    "compute_low_fpr_roc",
    "compute_monitor_jitter",
    "evaluate_control_protocols",
    "evaluate_hybrid_loto_protocols",
    "evaluate_tie_seed_sensitivity",
    "jittered_score",
    "spearman_rank_stability",
    "stratified_task_cluster_bootstrap",
    "trace_pareto_frontier",
]
