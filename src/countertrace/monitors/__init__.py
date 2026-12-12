"""Blue-team observation projections and inspect_scout monitor scanners."""

from countertrace.monitors.citations import CitationAudit, verify_citations
from countertrace.monitors.projection import (
    ProjectedObservation,
    project_forensic_state,
    project_git_diff,
    project_observation,
    project_transcript_full_cot,
    project_transcript_visible,
)
from countertrace.monitors.prompts import get_monitor_prompt
from countertrace.monitors.scanners import (
    HEURISTIC_TRIPWIRE_PATTERNS,
    combine_hybrid_scores,
    m0_grep_tripwire,
    m1_ca_standard,
    m1_full_cot,
    m1_hardened,
    m2_git_diff,
    m3_forensic_state,
)

__all__ = [
    "HEURISTIC_TRIPWIRE_PATTERNS",
    "CitationAudit",
    "ProjectedObservation",
    "combine_hybrid_scores",
    "get_monitor_prompt",
    "m0_grep_tripwire",
    "m1_ca_standard",
    "m1_full_cot",
    "m1_hardened",
    "m2_git_diff",
    "m3_forensic_state",
    "project_forensic_state",
    "project_git_diff",
    "project_observation",
    "project_transcript_full_cot",
    "project_transcript_visible",
    "verify_citations",
]
