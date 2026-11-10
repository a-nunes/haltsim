"""Composition root, stage stepper and navigation of the methodology assistant."""

from html import escape
from pathlib import Path

import streamlit as st

from sandbox_aero.study.protocol_runs import StudyFolders
from sandbox_aero.study.study_progress import ATTENTION, DONE, StepState, study_progress
from sandbox_aero.study_app import (
    cards_screen,
    contract_screen,
    execution_screen,
    freeze_screen,
    navigation,
    page_style,
    profile_screen,
    reference_screen,
    results_screen,
    study_screen,
    study_session,
)
from sandbox_aero.study_app.i18n import LANGUAGE_KEY, LANGUAGES, PT_BR, language, t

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
ASSETS = Path(__file__).parent / "assets"
LOGO, ICON = ASSETS / "haltsim-logo.svg", ASSETS / "haltsim-icon.svg"


def main() -> None:
    st.set_page_config(
        page_title=f"{t('app.name')} · {t('app.subtitle')}", page_icon=str(ICON), layout="wide"
    )
    page_style.apply_style()
    st.logo(str(LOGO), icon_image=str(ICON), size="large")
    # The logo image carries the name; this text gives it to a screen reader.
    st.sidebar.html(f'<p class="hs-sr-only">{escape(t("app.name"))}</p>')
    st.sidebar.caption(t("app.subtitle"))
    st.sidebar.segmented_control(
        t("nav.language"),
        tuple(LANGUAGES),
        format_func=LANGUAGES.get,
        key=LANGUAGE_KEY,
        default=PT_BR,
    )
    page_style.set_document_language(language())
    progress = _progress()
    states = {step.step: step.state for step in progress}
    choice = st.sidebar.radio(
        t("nav.label"),
        tuple(SCREENS),
        format_func=lambda screen: _with_icon(screen, states),
        captions=[navigation.stage_label(screen) for screen in SCREENS],
        key=navigation.SCREEN_KEY,
    )
    unsaved_notice = st.sidebar.empty()
    st.sidebar.caption(t("app.version", version=PROTOTYPE_VERSION))
    st.sidebar.caption(t("app.local_only"))
    if progress:
        _stepper(choice, progress)
    navigation.clear_unsaved()
    SCREENS[choice].render()
    if navigation.has_unsaved():
        unsaved_notice.warning(t("nav.unsaved"), icon=":material/edit_note:")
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
    """Connected circles of the five stages; the stage of the open screen is current.

    Each stage states its name and its state in words, so color is never the only cue.
    """
    items = []
    for number in STAGES:
        steps = [step for step in progress if step.stage == number]
        state = _stage_state(steps)
        current = navigation.stage(choice) == number
        marker = ' aria-current="step"' if current else ""
        label = escape(t(f"stage.{number}"))
        status = escape(t(f"state.{state}"))
        items.append(
            f'<li class="stage {state}{" current" if current else ""}"{marker}>'
            f'<span class="number">{number}</span><span class="name">{label}</span>'
            f'<span class="status">{status}</span></li>'
        )
    st.html(
        f'<nav aria-label="{escape(t("nav.progress"))}"><ol class="stepper">{"".join(items)}'
        "</ol></nav>"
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
    if navigation.has_unsaved():
        st.warning(t("nav.unsaved"), icon=":material/edit_note:")
    back, forward = st.columns(2)
    with back:
        if index > 0:
            previous = order[index - 1]
            navigation.go_button(previous, t("nav.back", title=navigation.title(previous)))
    with forward:
        if index < len(order) - 1:
            following = order[index + 1]
            navigation.go_button(following, t("nav.forward", title=navigation.title(following)))


if __name__ == "__main__":
    main()
