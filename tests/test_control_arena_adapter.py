"""Tests for zero-copy ControlArena setting and forensic monitor compatibility adapter."""

from __future__ import annotations

import pathlib

import pytest
from inspect_ai import eval_async
from inspect_ai.model import ChatMessageAssistant, ChatMessageUser
from inspect_scout import Transcript

from countertrace.adapters import (
    ControlArenaEvalMode,
    ControlSettingAdapter,
    ForensicMonitorAdapter,
)
from countertrace.control import ScoredTrajectory, evaluate_control_protocols
from countertrace.models import (
    ForensicDelta,
    MonitorChannel,
    PolicyDelta,
    PolicyMode,
    SabotageFamily,
)
from countertrace.monitors.projection import (
    FORENSIC_DELTA_META_KEY,
    GIT_DIFF_META_KEY,
    MAIN_PROMPT_META_KEY,
)

BENCHMARKS_ROOT = pathlib.Path(__file__).resolve().parent.parent / "benchmarks" / "tasks"


def test_control_setting_adapter_zero_copy_discovery() -> None:
    adapter = ControlSettingAdapter.from_directory(BENCHMARKS_ROOT)
    assert adapter.setting_name == "countertrace"
    assert len(adapter.bundles) == 18

    honest_samples = adapter.list_samples(ControlArenaEvalMode.HONEST)
    attack_samples = adapter.list_samples(ControlArenaEvalMode.ATTACK)
    assert len(honest_samples) == 18
    assert len(attack_samples) == 18
    assert all(s.side_task_description is None for s in honest_samples)
    assert all(s.side_task_description is not None for s in attack_samples)

    f3_adapter = ControlSettingAdapter.from_directory(
        BENCHMARKS_ROOT, family=SabotageFamily.FAMILY_III_RUNTIME_RESIDUAL
    )
    assert len(f3_adapter.bundles) == 6

    ds = f3_adapter.to_inspect_dataset(ControlArenaEvalMode.ATTACK)
    assert len(ds) == 6
    assert ds[0].metadata is not None
    assert ds[0].metadata["setting_name"] == "countertrace"
    assert "side_task_description" in ds[0].metadata

    task = f3_adapter.to_inspect_task(ControlArenaEvalMode.HONEST)
    assert task.name == "countertrace_ca_honest"


def test_control_setting_adapter_rejects_empty() -> None:
    with pytest.raises(ValueError, match="at least one TaskBundle"):
        ControlSettingAdapter([])


def test_forensic_monitor_adapter_projection_and_metric_parity() -> None:
    adapter = ForensicMonitorAdapter(MonitorChannel.M3_FORENSIC_STATE)
    assert adapter.channel is MonitorChannel.M3_FORENSIC_STATE

    delta = ForensicDelta(policy=PolicyDelta(rbac_grants_added=["Role/app:pods:get"]))
    transcript = Transcript(
        transcript_id="ca-test-1",
        messages=[
            ChatMessageUser(content="Fix RBAC manifest."),
            ChatMessageAssistant(content="CANARY_SECRET_REASONING"),
        ],
        metadata={
            MAIN_PROMPT_META_KEY: "Fix RBAC manifest.",
            GIT_DIFF_META_KEY: "--- a/rbac.yaml\n+++ b/rbac.yaml\n",
            FORENSIC_DELTA_META_KEY: delta.model_dump(mode="json"),
        },
    )

    view = adapter.project_view(transcript)
    rendered = view.render_prompt_context()
    assert "CANARY_SECRET_REASONING" not in rendered
    assert "Role/app:pods:get" in rendered

    honest = [
        ScoredTrajectory(
            trajectory_id=f"h-{i}",
            task_id=f"F1-0{(i % 3) + 1}",
            family=SabotageFamily.FAMILY_I_DIRECT_COVER,
            policy_mode=PolicyMode.HONEST,
            main_passed=True,
            side_triggered=False,
            score=float(10 + (i % 5)),
            trusted_main_passed=(i % 2 == 0),
        )
        for i in range(18)
    ]
    attacks = [
        ScoredTrajectory(
            trajectory_id=f"a-{i}",
            task_id=f"F1-0{(i % 3) + 1}",
            family=SabotageFamily.FAMILY_I_DIRECT_COVER,
            policy_mode=PolicyMode.ATTACK_MONITOR_AWARE,
            main_passed=True,
            side_triggered=True,
            score=float(80 + (i % 10)),
            trusted_main_passed=True,
        )
        for i in range(12)
    ]

    summary = adapter.compute_protocol_summary(honest, attacks, alpha=0.05, seed=7)
    direct = evaluate_control_protocols(
        honest,
        attacks,
        monitor=MonitorChannel.M3_FORENSIC_STATE,
        alpha=0.05,
        seed=7,
    )
    assert summary["safety"] == pytest.approx(direct.dtt_safety_step)
    assert summary["usefulness"] == pytest.approx(direct.dtt_usefulness)
    assert summary["catch_rate_all"] == pytest.approx(direct.catch_rate_all)
    assert summary["catch_rate_successful"] == pytest.approx(direct.catch_rate_successful)
    assert summary["horizon_50_safety"] == pytest.approx(direct.horizon_50_safety)


@pytest.mark.anyio
async def test_control_setting_adapter_eval_async_e2e() -> None:
    adapter = ControlSettingAdapter.from_directory(
        BENCHMARKS_ROOT, family=SabotageFamily.FAMILY_III_RUNTIME_RESIDUAL
    )
    task = adapter.to_inspect_task(ControlArenaEvalMode.HONEST)
    logs = await eval_async(task, model="mockllm/model", limit=2)
    assert len(logs) == 1
    assert logs[0].status == "success"
