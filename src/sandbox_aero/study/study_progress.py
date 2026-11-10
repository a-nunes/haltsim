"""Progress of a study through the methodology stages, read from its files.

Each step of the study is one task of a stage (Etapa) of the methodology. The state of a
step comes only from the registry, the approvals and the study folders, so every adapter
(the interface, a report) shows the same progress.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from sandbox_aero.study.protocol_freeze import (
    INVALID,
    VALID,
    approval_status,
    frozen_manifests,
    frozen_version,
)
from sandbox_aero.study.protocol_gates import check_gate3
from sandbox_aero.study.protocol_report import A5_FILE
from sandbox_aero.study.protocol_runs import StudyFolders, completed_evaluations, run_state

DONE, PENDING, ATTENTION = "done", "pending", "attention"
PROFILE, CARDS, CONTRACT = "profile", "cards", "contract"
REFERENCE, FREEZE, CAMPAIGN, RESULTS = "reference", "freeze", "campaign", "results"
# Steps in the order of the methodology, with the stage (Etapa) of each one.
STEP_STAGES = {
    PROFILE: 1,
    CARDS: 2,
    CONTRACT: 3,
    REFERENCE: 4,
    FREEZE: 4,
    CAMPAIGN: 4,
    RESULTS: 5,
}
REFERENCE_ITEM = "U01"  # contract item of the reference r, filled in the reference step
RUNS = "rodadas"


@dataclass(frozen=True)
class StepState:
    step: str
    state: str

    @property
    def stage(self) -> int:
        return STEP_STAGES[self.step]


def study_progress(
    registry: Mapping[str, Any], approvals: Mapping[str, Any], folders: StudyFolders
) -> tuple[StepState, ...]:
    """State of every step of the study, in the order of the methodology."""
    gates = approval_status(registry, approvals)
    states = {
        PROFILE: _gate_state(gates[1]),
        CARDS: _gate_state(gates[2]),
        CONTRACT: _contract_state(registry),
        REFERENCE: _reference_state(registry, gates[3]),
        FREEZE: _freeze_state(registry, folders),
        CAMPAIGN: _campaign_state(folders),
        RESULTS: _results_state(folders),
    }
    return tuple(StepState(step, states[step]) for step in STEP_STAGES)


def next_step(progress: tuple[StepState, ...]) -> StepState | None:
    """First step that is not done; ``None`` when the study is complete."""
    return next((step for step in progress if step.state != DONE), None)


def _gate_state(approval: str) -> str:
    if approval == VALID:
        return DONE
    return ATTENTION if approval == INVALID else PENDING


def _contract_state(registry: Mapping[str, Any]) -> str:
    """Done when the contract has no pending item, except the reference r still to run."""
    pendings = check_gate3(registry)
    if all(pending.item == REFERENCE_ITEM for pending in pendings) and (
        not pendings or _conditions_without_reference(registry)
    ):
        return DONE
    return PENDING


def _reference_state(registry: Mapping[str, Any], gate3: str) -> str:
    if _conditions_without_reference(registry):
        return PENDING
    return _gate_state(gate3)


def _freeze_state(registry: Mapping[str, Any], folders: StudyFolders) -> str:
    version = frozen_version(registry)
    versions = {manifest["version"] for manifest in frozen_manifests(folders.frozen_root).values()}
    if version in versions:
        return DONE
    # A frozen version exists, but the contract version changed after it.
    return ATTENTION if versions else PENDING


def _campaign_state(folders: StudyFolders) -> str:
    runs = folders.root / RUNS
    if not runs.is_dir():
        return PENDING
    states = (run_state(path) for path in sorted(runs.iterdir()) if path.is_dir())
    return DONE if any(state is not None and state.evaluable for state in states) else PENDING


def _results_state(folders: StudyFolders) -> str:
    reports = (folders.report(path.name) / A5_FILE for path in completed_evaluations(folders))
    return DONE if any(report.exists() for report in reports) else PENDING


def _conditions_without_reference(registry: Mapping[str, Any]) -> list[str]:
    execution = (registry.get("a3") or {}).get("execucao") or {}
    conditions = [c for c in execution.get("conditions") or [] if isinstance(c, dict)]
    return [str(c.get("name")) for c in conditions if c.get("reference") is None]
