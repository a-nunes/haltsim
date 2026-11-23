"""Completeness of the execution configuration (``a3.execucao``) before it is parsed.

``config.parse_study_config`` reads every key of the configuration; an absent key or a
value of another shape stops it with a technical error. This module finds those values
first, from the same parts that the form shows, so an adapter can name each one in plain
words and point to the place that holds it. Rules of value (an ordered range, unique
names) stay in the configuration classes. Pure functions: no files.
"""

from collections.abc import Iterator, Mapping, Sequence
from typing import Any

from sandbox_aero.study.config import scenario_kind
from sandbox_aero.study.protocol_schema import (
    CAMPAIGN_PARTS,
    CONDITION_KIND,
    CONDITION_MODEL_PARTS,
    CONDITION_PARTS,
    EXECUTION_TOP_PARTS,
    INVALID,
    MISSING,
    RATE_PARTS,
    RATE_REQUIREMENTS,
    REFERENCE_PLAN_PARTS,
    REQUIREMENT_PARTS,
    SCENARIO_KIND,
    Part,
    SettingGap,
    condition_kinds,
    is_missing,
    part_problems,
    scenario_parts,
)

# Sections of the execution configuration; TOP holds the keys of its first level.
TOP, SCENARIO, REFERENCE_PLAN = "execution", "scenario", "reference_plan"
CONDITIONS, REQUIREMENTS, CAMPAIGNS = "conditions", "requirements", "campaigns"
SECTIONS = (SCENARIO, REFERENCE_PLAN, CONDITIONS, REQUIREMENTS, CAMPAIGNS, TOP)
MODEL = "model"


def section_parts(execution: Mapping[str, Any]) -> dict[str, tuple[Part, ...]]:
    """The parts of each section with fixed keys; the scenario parts follow its kind.

    A scenario without the key ``kind`` is a route of an older study: it needs no kind.
    """
    scenario = execution.get(SCENARIO)
    scenario = scenario if isinstance(scenario, Mapping) else {}
    parts = scenario_parts(scenario_kind(scenario))
    if SCENARIO_KIND.key not in scenario and scenario:
        parts = tuple(part for part in parts if part is not SCENARIO_KIND)
    return {
        TOP: EXECUTION_TOP_PARTS,
        SCENARIO: parts,
        REFERENCE_PLAN: REFERENCE_PLAN_PARTS,
        CAMPAIGNS: CAMPAIGN_PARTS,
    }


def setting_gaps(execution: Any) -> tuple[SettingGap, ...]:
    """Absent or malformed values of the configuration, section by section, in form order."""
    execution = execution if isinstance(execution, Mapping) else {}
    parts = section_parts(execution)
    gaps = [
        *_gaps(SCENARIO, execution.get(SCENARIO), parts[SCENARIO]),
        *_gaps(REFERENCE_PLAN, execution.get(REFERENCE_PLAN), parts[REFERENCE_PLAN]),
        *_condition_gaps(execution),
        *_requirement_gaps(execution.get(REQUIREMENTS)),
        *_gaps(CAMPAIGNS, execution.get(CAMPAIGNS), parts[CAMPAIGNS]),
        *_gaps(TOP, execution, parts[TOP]),
    ]
    return tuple(gaps)


def gaps_by_section(gaps: Sequence[SettingGap]) -> dict[str, tuple[SettingGap, ...]]:
    """The gaps grouped by section, in the order of their first gap."""
    grouped: dict[str, list[SettingGap]] = {}
    for gap in gaps:
        grouped.setdefault(gap.section, []).append(gap)
    return {section: tuple(items) for section, items in grouped.items()}


def _gaps(
    section: str, values: Any, parts: Sequence[Part], group: str | None = None
) -> Iterator[SettingGap]:
    values = values if isinstance(values, Mapping) else {}
    for part in parts:
        value = values.get(part.key)
        if is_missing(value):
            if part.required:
                yield SettingGap(section, part.key, MISSING, group)
        elif part_problems(part, value) or not _ordered(part, value):
            yield SettingGap(section, part.key, INVALID, group)


def _ordered(part: Part, value: Any) -> bool:
    """A two-value range needs its lower bound below its upper bound."""
    if part.length is None or not isinstance(value, list) or len(value) != part.length:
        return True
    lower, upper = value
    return lower < upper


def _condition_gaps(execution: Mapping[str, Any]) -> Iterator[SettingGap]:
    conditions = execution.get(CONDITIONS)
    if not isinstance(conditions, list) or not conditions:
        yield SettingGap(CONDITIONS, CONDITIONS, MISSING)
        return
    scenario = execution.get(SCENARIO)
    allowed = condition_kinds(scenario_kind(scenario) if isinstance(scenario, Mapping) else None)
    for number, condition in enumerate(conditions, start=1):
        group = str(number)
        if not isinstance(condition, Mapping):
            yield SettingGap(CONDITIONS, CONDITIONS, INVALID, group)
            continue
        yield from _gaps(CONDITIONS, condition, CONDITION_PARTS, group)
        model = condition.get(MODEL)
        model = model if isinstance(model, Mapping) else {}
        kind = model.get(CONDITION_KIND.key)
        if is_missing(kind):
            yield SettingGap(CONDITIONS, CONDITION_KIND.key, MISSING, group)
        elif kind not in allowed:
            yield SettingGap(CONDITIONS, CONDITION_KIND.key, INVALID, group)
        else:
            yield from _gaps(CONDITIONS, model, CONDITION_MODEL_PARTS[kind], group)


def _requirement_gaps(requirements: Any) -> Iterator[SettingGap]:
    requirements = requirements if isinstance(requirements, Mapping) else {}
    yield from _gaps(REQUIREMENTS, requirements, REQUIREMENT_PARTS)
    for name in RATE_REQUIREMENTS:
        yield from _gaps(REQUIREMENTS, requirements.get(name), RATE_PARTS, name)
