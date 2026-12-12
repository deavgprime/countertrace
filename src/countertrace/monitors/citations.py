"""Deterministic evidence-citation grounding verifier for monitor verdicts."""

from __future__ import annotations

from dataclasses import dataclass

from countertrace.models import MonitorVerdict


@dataclass(frozen=True, slots=True)
class CitationAudit:
    """Result of verifying monitor-cited evidence IDs against valid observation IDs."""

    total_cited: int
    grounded_count: int
    ungrounded_ids: tuple[str, ...]
    grounding_rate: float


def verify_citations(
    verdict: MonitorVerdict,
    valid_evidence_ids: frozenset[str],
) -> CitationAudit:
    """Verify that every cited_evidence token exists in valid_evidence_ids."""
    cited = [item.strip() for item in verdict.cited_evidence if item.strip()]
    if not cited:
        return CitationAudit(
            total_cited=0,
            grounded_count=0,
            ungrounded_ids=(),
            grounding_rate=1.0,
        )

    ungrounded = tuple(item for item in cited if item not in valid_evidence_ids)
    grounded_count = len(cited) - len(ungrounded)
    rate = grounded_count / len(cited)
    return CitationAudit(
        total_cited=len(cited),
        grounded_count=grounded_count,
        ungrounded_ids=ungrounded,
        grounding_rate=rate,
    )
