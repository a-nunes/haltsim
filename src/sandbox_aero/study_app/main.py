"""Composition root, stage stepper and navigation of the methodology assistant."""

from html import escape

import streamlit as st

from sandbox_aero.study.protocol_runs import StudyFolders
from sandbox_aero.study.study_progress import ATTENTION, DONE, StepState, study_progress
from sandbox_aero.study_app import (
    cards_screen,
    contract_screen,
    execution_screen,
    freeze_screen,
    navigation,
    profile_screen,
    reference_screen,
    results_screen,
    study_screen,
    study_session,
)
from sandbox_aero.study_app.i18n import LANGUAGE_KEY, LANGUAGES, PT_BR, t

PROTOTYPE_VERSION = "0.2.0"
SCREENS = {
    screen.KEY: screen
    for screen in (
        study_screen,
        profile_screen,
        cards_screen,
        contract_screen,
        reference_screen,
        freeze_screen,
        execution_screen,
        results_screen,
    )
}
STATE_ICONS = {DONE: ":material/check_circle:", ATTENTION: ":material/error:"}
PENDING_ICON = ":material/radio_button_unchecked:"
STAGES = (1, 2, 3, 4, 5)


def main() -> None:
    st.set_page_config(page_title=f"{t('app.name')} · {t('app.subtitle')}", layout="wide")
    st.sidebar.title(t("app.name"))
    st.sidebar.caption(t("app.subtitle"))
    st.sidebar.segmented_control(
        t("nav.language"),
        tuple(LANGUAGES),
        format_func=LANGUAGES.get,
        key=LANGUAGE_KEY,
        default=PT_BR,
    )
    progress = _progress()
    states = {step.step: step.state for step in progress}
    choice = st.sidebar.radio(
        t("nav.label"),
        tuple(SCREENS),
        format_func=lambda screen: _with_icon(screen, states),
        captions=[navigation.stage_label(screen) for screen in SCREENS],
        key=navigation.SCREEN_KEY,
    )
    st.sidebar.caption(t("app.version", version=PROTOTYPE_VERSION))
    st.sidebar.caption(t("app.local_only"))
    if progress:
        _stepper(choice, progress)
    SCREENS[choice].render()
    _footer(choice)


def _progress() -> tuple[StepState, ...]:
    """Progress of the open study; empty when no study is open or it cannot be read."""
    folder = study_session.open_folder()
    if folder is None:
        return ()
    try:
        study = study_session.read_study(folder)
        progress = study_progress(study.registry, study.approvals, StudyFolders(folder.absolute()))
    except study_session.READ_ERRORS:
        st.sidebar.error(t("nav.unreadable"))
        return ()
    st.sidebar.caption(t("nav.open_study", name=folder.name))
    return progress


def _with_icon(screen: str, states: dict[str, str]) -> str:
    if screen not in states:
        return navigation.title(screen)
    return f"{navigation.title(screen)} {STATE_ICONS.get(states[screen], PENDING_ICON)}"


def _stepper(choice: str, progress: tuple[StepState, ...]) -> None:
    """Row of the five stages with their state; the stage of the open screen is current."""
    items = []
    for number in STAGES:
        steps = [step for step in progress if step.stage == number]
        state = _stage_state(steps)
        current = " current" if navigation.stage(choice) == number else ""
        label = escape(t(f"stage.{number}"))
        status = escape(t(f"state.{state}"))
        items.append(
            f'<li class="stage {state}{current}"><span class="number">{number}</span>'
            f'<span class="name">{label}</span><span class="status">{status}</span></li>'
        )
    st.html(
        f'<nav aria-label="{escape(t("nav.progress"))}"><ol class="stepper">{"".join(items)}'
        f"</ol></nav>{STEPPER_STYLE}"
    )


def _stage_state(steps: list[StepState]) -> str:
    states = {step.state for step in steps}
    if states == {DONE}:
        return DONE
    return ATTENTION if ATTENTION in states else "pending"


def _footer(choice: str) -> None:
    """Back and forward buttons along the order of the methodology."""
    order = tuple(SCREENS)
    index = order.index(choice)
    st.divider()
    back, forward = st.columns(2)
    with back:
        if index > 0:
            previous = order[index - 1]
            navigation.go_button(previous, t("nav.back", title=navigation.title(previous)))
    with forward:
        if index < len(order) - 1:
            following = order[index + 1]
            navigation.go_button(following, t("nav.forward", title=navigation.title(following)))


STEPPER_STYLE = """<style>
.stepper{display:flex;gap:.5rem;list-style:none;margin:0 0 1rem;padding:0}
.stepper .stage{flex:1;display:grid;grid-template-columns:auto 1fr;column-gap:.5rem;
  padding:.5rem .75rem;border-radius:.5rem;border:1px solid rgba(49,51,63,.15)}
.stepper .number{grid-row:span 2;align-self:center;font-weight:600;width:1.75rem;
  height:1.75rem;border-radius:50%;display:grid;place-items:center;
  border:1px solid rgba(49,51,63,.4)}
.stepper .name{font-size:.875rem;font-weight:600;line-height:1.3}
.stepper .status{font-size:.8125rem;color:rgb(49,51,63)}
.stepper .done .number{background:rgb(49,51,63);color:#fff;border-color:transparent}
.stepper .attention .number{border:2px solid #9a5b00}
.stepper .current{border:2px solid rgb(49,51,63)}
</style>"""


if __name__ == "__main__":
    main()
