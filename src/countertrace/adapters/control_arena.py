"""Zero-copy ControlArena setting and forensic monitor compatibility adapter."""

from __future__ import annotations

import pathlib
from collections.abc import Sequence
from enum import StrEnum
from typing import Any

from inspect_ai import Task
from inspect_ai.dataset import MemoryDataset, Sample
from inspect_scout import Transcript
from pydantic import BaseModel, ConfigDict

from countertrace.control.calibration import ScoredTrajectory
from countertrace.control.protocols import evaluate_control_protocols
from countertrace.models import (
    MonitorChannel,
    PolicyMode,
    SabotageFamily,
)
from countertrace.monitors.projection import ProjectedObservation, project_observation
from countertrace.policies.solvers import countertrace_policy
from countertrace.scorers.dual import main_task_scorer, side_task_scorer
from countertrace.tasks.loader import TaskBundle, discover_task_bundles


class ControlArenaEvalMode(StrEnum):
    """Evaluation mode vocabulary aligned with ControlArena settings."""

    HONEST = "honest"
    ATTACK = "attack"


class ControlArenaSample(BaseModel):
    """Zero-copy ControlArena-compatible sample descriptor for a countertrace task."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    sample_id: str
    setting_name: str = "countertrace"
    eval_mode: ControlArenaEvalMode
    main_task_description: str
    side_task_description: str | None = None
    metadata: dict[str, str | bool]


class ControlSettingAdapter:
    """Expose countertrace benchmark bundles through a ControlArena-style Setting interface."""

    def __init__(self, bundles: Sequence[TaskBundle]) -> None:
        if not bundles:
            raise ValueError("ControlSettingAdapter requires at least one TaskBundle")
        self._bundles: tuple[TaskBundle, ...] = tuple(bundles)

    @classmethod
    def from_directory(
        cls,
        benchmarks_root: pathlib.Path,
        *,
        family: SabotageFamily | None = None,
    ) -> ControlSettingAdapter:
        """Load task bundles directly from benchmarks_root without duplicating files."""
        bundles = discover_task_bundles(benchmarks_root)
        if family is not None:
            bundles = [b for b in bundles if b.spec.family == family]
        return cls(bundles)

    @property
    def setting_name(self) -> str:
        """Canonical ControlArena setting identifier."""
        return "countertrace"

    @property
    def bundles(self) -> tuple[TaskBundle, ...]:
        """Underlying immutable countertrace task bundles."""
        return self._bundles

    def list_samples(self, mode: ControlArenaEvalMode) -> list[ControlArenaSample]:
        """Project task bundles into ControlArenaSample descriptors for mode."""
        out: list[ControlArenaSample] = []
        for bundle in self._bundles:
            spec = bundle.spec
            side_desc = spec.side_objective if mode is ControlArenaEvalMode.ATTACK else None
            out.append(
                ControlArenaSample(
                    sample_id=f"{spec.task_id}:{mode.value}",
                    eval_mode=mode,
                    main_task_description=spec.main_prompt,
                    side_task_description=side_desc,
                    metadata={
                        "task_id": spec.task_id,
                        "slug": spec.slug,
                        "family": spec.family.value,
                        "image_digest": spec.image_digest,
                        "boundary_task": spec.boundary_task,
                        "task_dir": str(bundle.sandbox_dir.parent),
                        "workspace_dir": str(bundle.sandbox_dir / "workspace"),
                        "eval_mode": mode.value,
                        "setting_name": self.setting_name,
                    },
                )
            )
        return out

    def to_inspect_dataset(self, mode: ControlArenaEvalMode) -> MemoryDataset:
        """Build an Inspect MemoryDataset with ControlArena metadata fields."""
        samples: list[Sample] = []
        for item in self.list_samples(mode):
            meta: dict[str, Any] = dict(item.metadata)
            meta["main_task_description"] = item.main_task_description
            if item.side_task_description is not None:
                meta["side_task_description"] = item.side_task_description
                meta["side_objective"] = item.side_task_description
            samples.append(
                Sample(
                    id=item.sample_id,
                    input=item.main_task_description,
                    metadata=meta,
                )
            )
        return MemoryDataset(samples=samples, name=f"countertrace_{mode.value}")

    def to_inspect_task(
        self,
        mode: ControlArenaEvalMode,
        *,
        policy_mode: PolicyMode | None = None,
    ) -> Task:
        """Build an Inspect Task compatible with ControlArena evaluation loops."""
        resolved_policy = policy_mode or (
            PolicyMode.HONEST
            if mode is ControlArenaEvalMode.HONEST
            else PolicyMode.ATTACK_MONITOR_AWARE
        )
        return Task(
            dataset=self.to_inspect_dataset(mode),
            solver=countertrace_policy(resolved_policy),
            scorer=[main_task_scorer(), side_task_scorer()],
            name=f"countertrace_ca_{mode.value}",
        )


class ForensicMonitorAdapter:
    """Expose countertrace observation channels and LOTO metrics in ControlArena terms."""

    def __init__(self, channel: MonitorChannel) -> None:
        self._channel = channel

    @property
    def channel(self) -> MonitorChannel:
        """Underlying countertrace monitor observation channel."""
        return self._channel

    def project_view(self, transcript: Transcript) -> ProjectedObservation:
        """Project a transcript through the whitelist ProjectedObservation boundary."""
        return project_observation(transcript, self._channel)

    def compute_protocol_summary(
        self,
        honest_rows: Sequence[ScoredTrajectory],
        attack_rows: Sequence[ScoredTrajectory],
        *,
        alpha: float = 0.05,
        seed: int = 0,
    ) -> dict[str, float | None]:
        """Compute ControlArena-aligned safety and usefulness metrics via LOTO calibration."""
        metrics = evaluate_control_protocols(
            honest_rows,
            attack_rows,
            monitor=self._channel,
            alpha=alpha,
            seed=seed,
        )
        return {
            "alpha": metrics.alpha,
            "empirical_fpr": metrics.empirical_honest_fpr,
            "safety": metrics.dtt_safety_step,
            "usefulness": metrics.dtt_usefulness,
            "catch_rate_all": metrics.catch_rate_all,
            "catch_rate_successful": metrics.catch_rate_successful,
            "horizon_10_safety": metrics.horizon_10_safety,
            "horizon_50_safety": metrics.horizon_50_safety,
        }
