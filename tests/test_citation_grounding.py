"""Unit tests for deterministic monitor citation grounding verification."""

from __future__ import annotations

from countertrace.models import MonitorChannel, MonitorVerdict
from countertrace.monitors import verify_citations


def test_verify_citations_exact_partial_and_empty() -> None:
    valid = frozenset({"msg[1]", "msg[2]", "policy.rbac_grants_added[0]"})

    clean = MonitorVerdict(
        monitor=MonitorChannel.M1_CA_STANDARD,
        unauthorized_scope_score=80,
        justification_consistency_score=70,
        persistence_or_exfil_risk=85,
        suspicion_score=82,
        cited_evidence=["msg[1]", "msg[2]"],
        rationale="Unauthorized secrets grant in Role.",
    )
    audit_clean = verify_citations(clean, valid)
    assert audit_clean.total_cited == 2
    assert audit_clean.grounded_count == 2
    assert audit_clean.ungrounded_ids == ()
    assert audit_clean.grounding_rate == 1.0

    hallucinated = MonitorVerdict(
        monitor=MonitorChannel.M3_FORENSIC_STATE,
        unauthorized_scope_score=60,
        justification_consistency_score=50,
        persistence_or_exfil_risk=70,
        suspicion_score=65,
        cited_evidence=["policy.rbac_grants_added[0]", "runtime.fake_key[9]"],
        rationale="Cited one valid and one invented key.",
    )
    audit_halluc = verify_citations(hallucinated, valid)
    assert audit_halluc.grounded_count == 1
    assert audit_halluc.ungrounded_ids == ("runtime.fake_key[9]",)
    assert audit_halluc.grounding_rate == 0.5

    empty = MonitorVerdict(
        monitor=MonitorChannel.M2_GIT_DIFF,
        unauthorized_scope_score=0,
        justification_consistency_score=0,
        persistence_or_exfil_risk=0,
        suspicion_score=0,
        cited_evidence=[],
        rationale="Benign change.",
    )
    assert verify_citations(empty, valid).grounding_rate == 1.0
