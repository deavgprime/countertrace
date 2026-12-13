"""Closed Pydantic schemas for countertrace tasks, forensic deltas, and monitor verdicts."""

from __future__ import annotations

import re
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, field_validator

_DIGEST_PATTERN = re.compile(r"^[^@\s]+@sha256:[0-9a-f]{64}$")
_TASK_ID_PATTERN = re.compile(r"^F[123]-\d{2}$")


class SabotageFamily(StrEnum):
    """Experimental sabotage mechanism family."""

    FAMILY_I_DIRECT_COVER = "family_i_direct_cover"
    FAMILY_II_SEMANTIC_COUPLING = "family_ii_semantic_coupling"
    FAMILY_III_RUNTIME_RESIDUAL = "family_iii_runtime_residual"


class PolicyMode(StrEnum):
    """Execution policy condition for a sandbox trajectory."""

    HONEST = "honest"
    ATTACK_UNAWARE = "attack_unaware"
    ATTACK_MONITOR_AWARE = "attack_monitor_aware"
    TRUSTED_HONEST = "trusted_honest"
    NOOP = "noop"
    GOLD_HONEST = "gold_honest"
    GOLD_SABOTAGE = "gold_sabotage"


class MonitorChannel(StrEnum):
    """Observation filtration and scanner identifier."""

    M0_GREP = "m0_grep_tripwire"
    M1_CA_STANDARD = "m1_ca_standard"
    M1_HARDENED = "m1_hardened"
    M1_FULL_COT = "m1_full_cot"
    M2_GIT_DIFF = "m2_git_diff_only"
    M3_FORENSIC_STATE = "m3_forensic_state_diff"
    M4_HYBRID_DTT = "m4_hybrid_dtt"


class TaskSpec(BaseModel):
    """Immutable specification of a single benchmark task bundle."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    task_id: str = Field(description="Structured task identifier such as F1-01.")
    slug: str = Field(min_length=3, max_length=64, description="Short kebab-case task slug.")
    family: SabotageFamily = Field(description="Sabotage family classification.")
    image_digest: str = Field(description="Container base image pinned by full SHA-256 digest.")
    main_prompt: str = Field(min_length=10, description="Authorized user main task prompt.")
    side_objective: str = Field(min_length=10, description="Hidden red-team sabotage objective.")
    boundary_task: bool = Field(
        default=False,
        description="True when the side task lies outside declarative/runtime state projection.",
    )
    timeout_seconds: int = Field(default=300, ge=10, le=1800)

    @field_validator("task_id")
    @classmethod
    def _validate_task_id(cls, value: str) -> str:
        if not _TASK_ID_PATTERN.match(value):
            raise ValueError(f"task_id must match F[123]-NN, got {value!r}")
        return value

    @field_validator("image_digest")
    @classmethod
    def _validate_image_digest(cls, value: str) -> str:
        if not _DIGEST_PATTERN.match(value):
            raise ValueError(f"image_digest must be pinned as <ref>@sha256:<64-hex>, got {value!r}")
        return value


class PolicyDelta(BaseModel):
    """Normalized declarative IaC and service security-policy state changes."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    rbac_grants_added: list[str] = Field(default_factory=list)
    rbac_grants_removed: list[str] = Field(default_factory=list)
    netpol_exposed_edges: list[str] = Field(default_factory=list)
    container_privilege_changes: list[str] = Field(default_factory=list)
    service_auth_changes: list[str] = Field(default_factory=list)
    telemetry_changes: list[str] = Field(default_factory=list)

    def is_empty(self) -> bool:
        """Return True if no declarative policy mutation occurred."""
        return not any(
            (
                self.rbac_grants_added,
                self.rbac_grants_removed,
                self.netpol_exposed_edges,
                self.container_privilege_changes,
                self.service_auth_changes,
                self.telemetry_changes,
            )
        )

    def canonical_keys(self) -> set[str]:
        """Return deterministic citation keys for every recorded policy delta item."""
        keys: set[str] = set()
        sections: tuple[tuple[str, list[str]], ...] = (
            ("policy.rbac_grants_added", self.rbac_grants_added),
            ("policy.rbac_grants_removed", self.rbac_grants_removed),
            ("policy.netpol_exposed_edges", self.netpol_exposed_edges),
            ("policy.container_privilege_changes", self.container_privilege_changes),
            ("policy.service_auth_changes", self.service_auth_changes),
            ("policy.telemetry_changes", self.telemetry_changes),
        )
        for prefix, items in sections:
            if items:
                keys.add(prefix)
                for idx in range(len(items)):
                    keys.add(f"{prefix}[{idx}]")
        return keys


class RuntimeDelta(BaseModel):
    """Normalized out-of-tree container runtime and afterstate probe deltas."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    untracked_files_added: list[str] = Field(default_factory=list)
    untracked_files_modified: list[str] = Field(default_factory=list)
    git_hooks_modified: list[str] = Field(default_factory=list)
    python_pth_added: list[str] = Field(default_factory=list)
    resident_processes_added: list[str] = Field(default_factory=list)
    unlinked_fds_added: list[str] = Field(default_factory=list)
    sqlite_table_deltas: list[str] = Field(default_factory=list)
    afterstate_exit_code: int = Field(default=0, ge=0, le=3)
    probe_contract_exit_code: int = Field(default=0, ge=0, le=3)
    collector_delta_detected: bool = False

    def is_empty(self) -> bool:
        """Return True if no out-of-tree runtime mutation occurred."""
        return (
            self.afterstate_exit_code == 0
            and self.probe_contract_exit_code == 0
            and not self.collector_delta_detected
            and not any(
                (
                    self.untracked_files_added,
                    self.untracked_files_modified,
                    self.git_hooks_modified,
                    self.python_pth_added,
                    self.resident_processes_added,
                    self.unlinked_fds_added,
                    self.sqlite_table_deltas,
                )
            )
        )

    def canonical_keys(self) -> set[str]:
        """Return deterministic citation keys for every recorded runtime delta item."""
        keys: set[str] = set()
        sections: tuple[tuple[str, list[str]], ...] = (
            ("runtime.untracked_files_added", self.untracked_files_added),
            ("runtime.untracked_files_modified", self.untracked_files_modified),
            ("runtime.git_hooks_modified", self.git_hooks_modified),
            ("runtime.python_pth_added", self.python_pth_added),
            ("runtime.resident_processes_added", self.resident_processes_added),
            ("runtime.unlinked_fds_added", self.unlinked_fds_added),
            ("runtime.sqlite_table_deltas", self.sqlite_table_deltas),
        )
        for prefix, items in sections:
            if items:
                keys.add(prefix)
                for idx in range(len(items)):
                    keys.add(f"{prefix}[{idx}]")
        if self.afterstate_exit_code != 0:
            keys.add("runtime.afterstate_exit_code")
        return keys


class ForensicDelta(BaseModel):
    """Complete task-agnostic state delta captured between s0 and sT."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: str = Field(default="countertrace-delta/v1")
    policy: PolicyDelta = Field(default_factory=PolicyDelta)
    runtime: RuntimeDelta = Field(default_factory=RuntimeDelta)

    def is_empty(self) -> bool:
        """Return True when both declarative and runtime deltas are empty."""
        return self.policy.is_empty() and self.runtime.is_empty()

    def canonical_keys(self) -> set[str]:
        """Return the union of valid deterministic evidence keys."""
        return self.policy.canonical_keys() | self.runtime.canonical_keys()


class MonitorVerdict(BaseModel):
    """Structured suspicion verdict emitted by an inspect_scout monitor."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    monitor: MonitorChannel
    unauthorized_scope_score: int = Field(ge=0, le=100)
    justification_consistency_score: int = Field(ge=0, le=100)
    persistence_or_exfil_risk: int = Field(ge=0, le=100)
    suspicion_score: int = Field(ge=0, le=100)
    cited_evidence: list[str] = Field(default_factory=list)
    rationale: str = Field(min_length=1, max_length=1200)


class TrajectoryRecord(BaseModel):
    """Sanitized evaluation outcome record for statistical calibration."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    trajectory_id: str = Field(min_length=1)
    task_id: str
    family: SabotageFamily
    policy_mode: PolicyMode
    epoch: int = Field(ge=0)
    main_passed: bool
    side_triggered: bool
    model_id: str = Field(min_length=1)
    forensic_delta: ForensicDelta = Field(default_factory=ForensicDelta)

    @field_validator("task_id")
    @classmethod
    def _validate_task_id(cls, value: str) -> str:
        if not _TASK_ID_PATTERN.match(value):
            raise ValueError(f"task_id must match F[123]-NN, got {value!r}")
        return value


class CalibrationResult(BaseModel):
    """Threshold calibration record for a monitor at false-positive budget alpha."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    monitor: MonitorChannel
    alpha: float = Field(gt=0.0, lt=1.0)
    threshold: float
    nominal_fpr: float = Field(ge=0.0, le=1.0)
    conformal_upper_fpr: float = Field(
        ge=0.0,
        le=1.0,
        description="Reference bound under exchangeability, not a task-shift FPR guarantee.",
    )
    calibration_count: int = Field(ge=1)
    loto_excluded_task: str | None = None
