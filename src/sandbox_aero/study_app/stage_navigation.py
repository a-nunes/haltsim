"""The sidebar tree of stages and sub-steps, and the stage stepper on top of the page.

The tree shows the start item (Início), then each stage (Etapa) by number and name. The
stage of the open sub-step is open: its sub-steps show their number, name and state icon,
and the open one sits on a highlighted row. Any other stage shows only its heading and its
state; a click opens its first sub-step that is not done. Each icon has its own shape (check,
dot, ring, exclamation, hourglass), and the tooltip names the state, so color is never the
only cue. A done stage after a stage that is not done waits for it ("aguarda a etapa N"):
the cascade of the core decides it; the approvals do not change.
"""

from collections.abc import Mapping
from html import escape

import streamlit as st

from sandbox_aero.study.study_progress import (
    ATTENTION,
    DONE,
    PENDING,
    WAITING,
    StepState,
    blocking_stage,
    cascade,
)
from sandbox_aero.study_app import navigation, substeps
from sandbox_aero.study_app.i18n import t

CURRENT = "current"
ICONS = {
    DONE: ":material/check_circle:",
    PENDING: ":material/radio_button_unchecked:",
    ATTENTION: ":material/error:",
    WAITING: ":material/hourglass_empty:",
    CURRENT: ":material/radio_button_checked:",
}
NAV_PREFIX = "hs-nav-"  # key prefix of a tree row; the style colors the icon by state
# White check of a done stage in the stepper, drawn by the style (two borders, rotated).
CHECK_MARK = '<span class="check" aria-hidden="true"></span>'


def stage_states(progress: tuple[StepState, ...]) -> dict[int, str]:
    """State of each stage from the cascaded progress of the core: the worst of its steps.

    A stage whose steps are all done but wait for an earlier stage is ``WAITING``.
    """
    states = {}
    for stage in substeps.STAGES:
        steps = {step.state for step in cascade(progress) if step.stage == stage.number}
        if steps == {DONE}:
            states[stage.number] = DONE
        elif ATTENTION in steps:
            states[stage.number] = ATTENTION
        else:
            states[stage.number] = WAITING if steps == {WAITING} else PENDING
    return states


def state_words(state: str, blocking: int | None) -> str:
    """A state in words; a waiting state names the stage it waits for."""
    if state == WAITING:
        return t("state.waiting", stage=blocking)
    return t(f"state.{state}")


def blocking(progress: tuple[StepState, ...]) -> int | None:
    """The stage that later done stages wait for (``None`` when every step is done)."""
    return blocking_stage(progress)


def sidebar_tree(
    current: str, states: Mapping[str, str], stages: Mapping[int, str], waits_for: int | None
) -> None:
    """Draw the tree in the sidebar; a row click opens its sub-step.

    ``waits_for`` is the stage that a waiting stage or sub-step waits for.
    """
    sidebar = st.sidebar.container(key="hs-tree")
    with sidebar:
        _row(navigation.HOME, navigation.name(navigation.HOME), current, DONE, waits_for)
        open_stage = navigation.stage_of(current)
        for stage in substeps.STAGES:
            number = stage.number
            state = stages.get(number, PENDING)
            heading = f"{number}. {t(f'stage.{number}')}"
            if number != open_stage:
                _stage_row(stage, heading, state, states, waits_for)
                continue
            words = escape(t("nav.stage_state", state=state_words(state, waits_for)))
            st.html(
                f'<p class="hs-stage-open"><strong>{escape(heading)}</strong>'
                f'<span class="hs-sr-only"> {words}</span></p>'
            )
            with st.container(key=f"hs-substeps-{number}"):
                for step in stage.substeps:
                    _row(
                        step.key,
                        navigation.label(step.key),
                        current,
                        states.get(step.key),
                        waits_for,
                    )
        _help_row(current)


def _help_row(current: str) -> None:
    """The Help item, apart from the stages: the full methodology text."""
    shown = CURRENT if current == navigation.HELP else "help"
    with st.container(key=f"{NAV_PREFIX}{shown}-help"):
        st.button(
            t("nav.help"),
            key="nav-help",
            icon=":material/menu_book:",
            type="tertiary",
            help=t("nav.help_tip"),
            on_click=navigation.go_to,
            args=(navigation.HELP,),
            width="stretch",
        )


def _stage_row(
    stage: substeps.Stage,
    heading: str,
    state: str,
    states: Mapping[str, str],
    waits_for: int | None,
) -> None:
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
            help=t("nav.stage_state", state=state_words(state, waits_for)),
            on_click=navigation.go_to,
            args=(first,),
            width="stretch",
        )
        if state != PENDING:
            st.caption(state_words(state, waits_for))


def _row(key: str, text: str, current: str, state: str | None, waits_for: int | None) -> None:
    shown = CURRENT if key == current else (state or PENDING)
    words = state_words(state, waits_for) if state else ""
    help = t("nav.current") if shown == CURRENT else words or None
    with st.container(key=f"{NAV_PREFIX}{shown}-{_css(key)}"):
        st.button(
            text,
            key=f"nav-{_css(key)}",
            icon=None if key == navigation.HOME else ICONS[shown],
            type="tertiary",
            help=help,
            on_click=navigation.go_to,
            args=(key,),
            width="stretch",
        )


def _css(key: str) -> str:
    return key.replace(".", "-")


def stepper(current: str, stages: Mapping[int, str], waits_for: int | None) -> None:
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
            f'<span class="status">{escape(state_words(state, waits_for))}</span></li>'
        )
    st.html(
        f'<nav aria-label="{escape(t("nav.progress"))}"><ol class="stepper">{"".join(items)}'
        "</ol></nav>"
    )
