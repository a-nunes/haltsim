"""Plain words for the gaps of the execution configuration and the method parameters.

The core finds each absent or malformed value (``protocol_schema.SettingGap``); this module
names it by the catalog name of its key and groups it by condition, requirement or sheet:
"Condição 2: falta preencher: teto." No configuration key and no technical text reach the
screen; the key stays in the (?) help of the field.
"""

from collections.abc import Iterable, Sequence

import streamlit as st

from sandbox_aero.study.execution_completeness import CONDITIONS, REQUIREMENTS, SCENARIO
from sandbox_aero.study.protocol_schema import INVALID, MISSING, SettingGap
from sandbox_aero.study_app import navigation
from sandbox_aero.study_app.formatting import joined
from sandbox_aero.study_app.i18n import known, t

PARAMETERS = "parameters"
SCENARIO_KIND = "scenario_kind"  # catalog name of the key "kind" of the scenario


def setting_name(gap: SettingGap) -> str:
    """The name of the configuration key of ``gap``, as the form shows it."""
    if gap.section == SCENARIO and gap.key == "kind":
        return t(f"config.{SCENARIO_KIND}")
    return t(f"config.{gap.key}") if known(f"config.{gap.key}") else gap.key


def gap_lines(gaps: Iterable[SettingGap]) -> list[str]:
    """One sentence per group of gaps: what is missing, then what has the wrong format."""
    groups: dict[tuple[str, str | None], list[SettingGap]] = {}
    for gap in gaps:
        groups.setdefault((gap.section, gap.group), []).append(gap)
    lines = []
    for (section, group), items in groups.items():
        if section == CONDITIONS and any(gap.key == CONDITIONS for gap in items):
            lines.append(t("gaps.no_conditions"))
            continue
        owner = _owner(section, group)
        lines.append(
            " ".join(
                _sentence(problem, [_lower(setting_name(gap)) for gap in found], owner)
                for problem in (MISSING, INVALID)
                if (found := [gap for gap in items if gap.problem == problem])
            )
        )
    return lines


def _sentence(problem: str, names: list[str], owner: str | None) -> str:
    """ "Falta preencher: a e b." or, inside a group, "Condição 2: falta preencher a e b."."""
    if owner is None:
        return t(f"gaps.{problem}", names=joined(names))
    return t(f"gaps.{problem}_in", group=owner, names=joined(names))


def _owner(section: str, group: str | None) -> str | None:
    if group is None:
        return None
    if section == CONDITIONS:
        return t("gaps.condition", number=group)
    if section == REQUIREMENTS:
        return t(f"requirement.{group}")
    if section == PARAMETERS:
        return t("gaps.sheet", name=group)
    return group


def _lower(name: str) -> str:
    """A name inside a sentence: first letter in lower case, unless it is an acronym."""
    head = name.split(" ", 1)[0]
    return name if head.isupper() else name[:1].lower() + name[1:]


def show_gaps_by_step(gaps: Sequence[SettingGap], *, screen: str = "contract") -> None:
    """The gaps grouped by the sub-step that holds them, each group with its open button."""
    by_step: dict[str | None, list[SettingGap]] = {}
    for gap in gaps:
        part = gap.section if gap.section != PARAMETERS else "A2.04"
        owner = next(
            (s.key for s in navigation.all_substeps() if part in s.parts),
            None,
        )
        by_step.setdefault(owner, []).append(gap)
    for owner, items in by_step.items():
        with st.container(border=True, key=f"hs-gaps-{owner or 'other'}".replace(".", "-")):
            lines = gap_lines(items)
            if owner is not None:
                lines.append(t("gaps.open", number=navigation.number(owner)))
            st.markdown("\n".join(f"- {line}" for line in lines))
            if owner is not None:
                open_step_button(owner, key=f"gaps.open.{screen}.{owner}")


def open_step_button(owner: str, *, key: str) -> None:
    """A visible action button that opens the sub-step ``owner``."""
    with st.container(key=f"hs-open-{key}".replace(".", "-")):
        navigation.go_button(
            owner,
            t("pendings.open", number=navigation.number(owner)),
            key=key,
            icon=":material/arrow_forward:",
            type="secondary",
            help=t("nav.opens", title=navigation.label(owner)),
        )
