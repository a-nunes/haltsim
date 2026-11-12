"""The sidebar tree of stages and sub-steps, and the stage stepper on top of the page.

The tree shows the study item, then each stage (Etapa) by number and name. The stage of
the open sub-step is open: its sub-steps show their number, name and state icon, and the
open one sits on a highlighted row. Any other stage shows only its heading and its state;
a click opens its first sub-step that is not done. Each icon has its own shape (check,
dot, ring, exclamation), and the tooltip names the state, so color is never the only cue.
"""

from collections.abc import Mapping
from html import escape

import streamlit as st

from sandbox_aero.study.study_progress import ATTENTION, DONE, PENDING, StepState
from sandbox_aero.study_app import navigation, substeps
from sandbox_aero.study_app.i18n import t

CURRENT = "current"
ICONS = {
    DONE: ":material/check_circle:",
    PENDING: ":material/radio_button_unchecked:",
    ATTENTION: ":material/error:",
    CURRENT: ":material/radio_button_checked:",
}
NAV_PREFIX = "hs-nav-"  # key prefix of a tree row; the style colors the icon by state
# White check of a done stage in the stepper, drawn by the style (two borders, rotated).
CHECK_MARK = '<span class="check" aria-hidden="true"></span>'


def stage_states(progress: tuple[StepState, ...]) -> dict[int, str]:
    """State of each stage from the study progress of the core: the worst of its steps."""
    states = {}
    for stage in substeps.STAGES:
        steps = {step.state for step in progress if step.stage == stage.number}
        if steps == {DONE}:
            states[stage.number] = DONE
        else:
            states[stage.number] = ATTENTION if ATTENTION in steps else PENDING
    return states


def sidebar_tree(current: str, states: Mapping[str, str], stages: Mapping[int, str]) -> None:
    """Draw the tree in the sidebar; a row click opens its sub-step."""
    sidebar = st.sidebar.container(key="hs-tree")
    with sidebar:
        _row(navigation.STUDY, navigation.name(navigation.STUDY), current, DONE)
        open_stage = navigation.stage_of(current)
        for stage in substeps.STAGES:
            number = stage.number
            state = stages.get(number, PENDING)
            heading = f"{number}. {t(f'stage.{number}')}"
            if number != open_stage:
                _stage_row(stage, heading, state, states)
                continue
            words = escape(t("nav.stage_state", state=t(f"state.{state}")))
            st.html(
                f'<p class="hs-stage-open"><strong>{escape(heading)}</strong>'
                f'<span class="hs-sr-only"> {words}</span></p>'
            )
            with st.container(key=f"hs-substeps-{number}"):
                for step in stage.substeps:
                    _row(step.key, navigation.label(step.key), current, states.get(step.key))


def _stage_row(stage: substeps.Stage, heading: str, state: str, states: Mapping[str, str]) -> None:
    """A closed stage: its heading and its state; a click opens its first open sub-step."""
    first = next(
        (step.key for step in stage.substeps if states.get(step.key) != DONE),
        stage.substeps[0].key,
    )
    with st.container(key=f"{NAV_PREFIX}stage-{state}-{stage.number}"):
        st.button(
            heading,
            key=f"nav-stage-{stage.number}",
            icon=ICONS[state],
            type="tertiary",
            help=t("nav.stage_state", state=t(f"state.{state}")),
            on_click=navigation.go_to,
            args=(first,),
            width="stretch",
        )
        if state != PENDING:
            st.caption(t(f"state.{state}"))


def _row(key: str, text: str, current: str, state: str | None) -> None:
    shown = CURRENT if key == current else (state or PENDING)
    words = t(f"state.{state}") if state else ""
    help = t("nav.current") if shown == CURRENT else words or None
    with st.container(key=f"{NAV_PREFIX}{shown}-{_css(key)}"):
        st.button(
            text,
            key=f"nav-{_css(key)}",
            icon=None if key == navigation.STUDY else ICONS[shown],
            type="tertiary",
            help=help,
            on_click=navigation.go_to,
            args=(key,),
            width="stretch",
        )


def _css(key: str) -> str:
    return key.replace(".", "-")


def stepper(current: str, stages: Mapping[int, str]) -> None:
    """Connected circles of the five stages; the stage of the open sub-step is current.

    A done stage is a filled green circle with a white check; the current stage is a
    filled ink circle with a bold name; a later stage is white with a gray ring. The line
    is ink up to the current stage. Each stage states its name and its state in words.
    """
    open_stage = navigation.stage_of(current)
    items = []
    for stage in substeps.STAGES:
        number = stage.number
        state = stages.get(number, PENDING)
        is_current = open_stage == number
        reached = open_stage is not None and number <= open_stage
        classes = " ".join(
            name for name, on in ((state, True), (CURRENT, is_current), ("reached", reached)) if on
        )
        marker = ' aria-current="step"' if is_current else ""
        mark = CHECK_MARK if state == DONE and not is_current else str(number)
        items.append(
            f'<li class="stage {classes}"{marker}>'
            f'<span class="number">{mark}</span>'
            f'<span class="name">{escape(t(f"stage.{number}"))}</span>'
            f'<span class="status">{escape(t(f"state.{state}"))}</span></li>'
        )
    st.html(
        f'<nav aria-label="{escape(t("nav.progress"))}"><ol class="stepper">{"".join(items)}'
        "</ol></nav>"
    )
