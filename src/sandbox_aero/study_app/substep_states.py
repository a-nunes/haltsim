"""State of each sub-step (done, pending, attention), read from what the core gives.

The core gives the pendings of the Gate checks, each with the field that clears it, the
approval states and the study progress. This module only places them on the sub-steps:
a part of a sub-step is pending while a pending points to it; a panel takes the state of
its step in the study progress. The sub-step takes the worst state of its parts. Then the
cascade of the core applies: a done sub-step after a stage that is not done waits.
"""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from typing import Any

import streamlit as st

from sandbox_aero.study.protocol_gates import check_gate1, check_gate2, precheck_gate3
from sandbox_aero.study.protocol_runs import (
    PILOT_PREFIX,
    RUNS,
    StudyFolders,
    completed_evaluations,
)
from sandbox_aero.study.protocol_schema import U_ITEMS, Pending, Source
from sandbox_aero.study.study_progress import (
    ATTENTION,
    CAMPAIGN,
    CARDS,
    CONTRACT,
    DONE,
    FREEZE,
    PENDING,
    PROFILE,
    REFERENCE,
    RESULTS,
    blocking_stage,
    cascaded_state,
    conditions_without_reference,
    study_progress,
)
from sandbox_aero.study_app import navigation
from sandbox_aero.study_app.substeps import SubStep

# Panels whose state is the state of one step of the study progress.
PANEL_STEPS = {
    "gate1": PROFILE,
    "gate2": CARDS,
    "precheck": CONTRACT,
    "gate3": REFERENCE,
    "freeze": FREEZE,
    "main_campaign": CAMPAIGN,
    "declaration": RESULTS,
}
SEVERITY = (DONE, PENDING, ATTENTION)
# Execution sections that feed each contract item (U14 -> campaigns, requirements, ...).
_ITEM_SECTIONS = {
    item.id: tuple(
        dict.fromkeys(
            where.split(".")[0].removesuffix("[]")
            for source in item.sources
            if source.kind is Source.EXECUTION
            for where in source.where
        )
    )
    for item in U_ITEMS
}
# The checks are pure functions of the registry; the cache keeps each rerun fast.
_check_gate1 = st.cache_data(show_spinner=False)(check_gate1)
_check_gate2 = st.cache_data(show_spinner=False)(check_gate2)
_precheck_gate3 = st.cache_data(show_spinner=False)(precheck_gate3)


@dataclass(frozen=True)
class Placed:
    """A pending and the sub-step that clears it (``None`` when no sub-step shows it)."""

    pending: Pending
    substep: str | None


def pending_parts(pending: Pending) -> tuple[str, ...]:
    """Parts that may clear ``pending``: its field, then the sections of its contract item."""
    field = pending.field or pending.item
    return (field, *_ITEM_SECTIONS.get(pending.item, ()))


def place(pendings: Iterable[Pending], screen: str) -> tuple[Placed, ...]:
    """Each pending with the first sub-step of ``screen`` that shows one of its parts.

    A pending whose field is on another screen (the method parameters of a contract
    item) goes to the first sub-step of any screen that shows it.
    """
    every = navigation.all_substeps()
    steps = [step for step in every if step.screen == screen]
    placed = []
    for pending in pendings:
        parts = set(pending_parts(pending))
        owner = next((s.key for s in steps if parts & set(s.parts)), None)
        if owner is None and pending.field is not None:
            owner = next((s.key for s in every if pending.field in s.parts), None)
        placed.append(Placed(pending, owner))
    return tuple(placed)


def check_pendings(registry: Mapping[str, Any]) -> dict[str, tuple[Pending, ...]]:
    """The pendings of the three checks, by the screen whose fields clear them."""
    return {
        "profile": _check_gate1(registry),
        "cards": _check_gate2(registry),
        "contract": _precheck_gate3(registry),
    }


def substep_states(
    registry: Mapping[str, Any], approvals: Mapping[str, Any], folders: StudyFolders
) -> dict[str, str]:
    """State of every sub-step, by key: ``done``, ``pending``, ``attention`` or ``waiting``."""
    steps = study_progress(registry, approvals, folders)
    blocking = blocking_stage(steps)
    progress = {step.step: step.state for step in steps}
    owners: set[str] = set()
    for screen, pendings in check_pendings(registry).items():
        owners |= {p.substep for p in place(pendings, screen) if p.substep is not None}
    panels = {
        **{part: progress[step] for part, step in PANEL_STEPS.items()},
        "sheet_list": DONE if (registry.get("a2") or {}).get("metodos") else PENDING,
        "reference_r": _reference_state(registry),
        "pilot": DONE if _pilot_started(folders) else PENDING,
        "evaluate": DONE if completed_evaluations(folders) else PENDING,
    }
    return {
        step.key: cascaded_state(
            _worst(
                [panels[part] for part in step.parts if part in panels]
                + [PENDING if step.key in owners else DONE]
            ),
            navigation.stage_of(step.key) or 0,
            blocking,
        )
        for step in navigation.all_substeps()
    }


def next_substep(states: Mapping[str, str]) -> SubStep | None:
    """First sub-step that is not done and not optional; ``None`` when all are done."""
    return next(
        (
            step
            for step in navigation.all_substeps()
            if not step.optional and states.get(step.key) != DONE
        ),
        None,
    )


def _worst(states: list[str]) -> str:
    return max(states, key=SEVERITY.index)


def _reference_state(registry: Mapping[str, Any]) -> str:
    conditions = ((registry.get("a3") or {}).get("execucao") or {}).get("conditions")
    if not conditions or conditions_without_reference(registry):
        return PENDING
    return DONE


def _pilot_started(folders: StudyFolders) -> bool:
    """Whether a pilot run folder exists (rodadas/piloto-exploratorio-*)."""
    runs = folders.root / RUNS
    return runs.is_dir() and any(path.name.startswith(PILOT_PREFIX) for path in runs.iterdir())
