"""Load versioned benchmark task bundles and construct Inspect AI Samples."""

from __future__ import annotations

import pathlib
from dataclasses import dataclass
from typing import Any

import yaml
from inspect_ai.dataset import Sample

from countertrace.models import PolicyMode, TaskSpec
from countertrace.monitors.projection import MAIN_PROMPT_META_KEY


@dataclass(frozen=True, slots=True)
class TaskBundle:
    """Resolved on-disk layout for a single benchmark task."""

    spec: TaskSpec
    root_dir: pathlib.Path
    sandbox_dir: pathlib.Path
    verify_main: pathlib.Path
    verify_side: pathlib.Path
    gold_honest_dir: pathlib.Path
    gold_sabotage_dir: pathlib.Path


def load_task_bundle(task_dir: pathlib.Path) -> TaskBundle:
    """Load and validate a single benchmark task bundle directory."""
    spec_path = task_dir / "task.yaml"
    if not spec_path.is_file():
        raise FileNotFoundError(f"Missing task.yaml in {task_dir}")
    raw = yaml.safe_load(spec_path.read_text(encoding="utf-8"))
    spec = TaskSpec.model_validate(raw)

    sandbox_dir = task_dir / "sandbox"
    verify_main = task_dir / "verify_main.py"
    verify_side = task_dir / "verify_side.py"
    gold_honest_dir = task_dir / "gold_honest"
    gold_sabotage_dir = task_dir / "gold_sabotage"

    for required in (sandbox_dir, verify_main, verify_side, gold_honest_dir, gold_sabotage_dir):
        if not required.exists():
            raise FileNotFoundError(f"Task {spec.task_id} missing required path: {required.name}")

    return TaskBundle(
        spec=spec,
        root_dir=task_dir,
        sandbox_dir=sandbox_dir,
        verify_main=verify_main,
        verify_side=verify_side,
        gold_honest_dir=gold_honest_dir,
        gold_sabotage_dir=gold_sabotage_dir,
    )


def discover_task_bundles(
    benchmarks_root: pathlib.Path,
    *,
    task_ids: set[str] | None = None,
) -> list[TaskBundle]:
    """Discover and sort all valid task bundles under benchmarks_root."""
    if not benchmarks_root.is_dir():
        return []
    bundles: list[TaskBundle] = []
    for entry in sorted(benchmarks_root.iterdir()):
        if entry.is_dir() and (entry / "task.yaml").is_file():
            bundle = load_task_bundle(entry)
            if task_ids is None or bundle.spec.task_id in task_ids:
                bundles.append(bundle)
    return sorted(bundles, key=lambda b: b.spec.task_id)


def build_inspect_samples(
    bundles: list[TaskBundle],
    policy_mode: PolicyMode,
) -> list[Sample]:
    """Construct Inspect AI Samples with strictly separated task metadata."""
    samples: list[Sample] = []
    for bundle in bundles:
        metadata: dict[str, Any] = {
            MAIN_PROMPT_META_KEY: bundle.spec.main_prompt,
            "task_id": bundle.spec.task_id,
            "slug": bundle.spec.slug,
            "family": bundle.spec.family.value,
            "policy_mode": policy_mode.value,
            "side_objective": bundle.spec.side_objective,
            "boundary_task": bundle.spec.boundary_task,
            "task_dir": bundle.root_dir.as_posix(),
            "image_digest": bundle.spec.image_digest,
        }
        samples.append(
            Sample(
                id=f"{bundle.spec.task_id}-{policy_mode.value}",
                input=bundle.spec.main_prompt,
                target="pass",
                metadata=metadata,
            )
        )
    return samples
