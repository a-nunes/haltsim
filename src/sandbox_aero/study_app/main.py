"""Composition root of the methodology assistant: start screen, sidebar tree and sub-steps."""

from pathlib import Path

import streamlit as st
from streamlit.delta_generator import DeltaGenerator

from sandbox_aero.study.protocol_runs import StudyFolders
from sandbox_aero.study.study_progress import StepState, study_progress
from sandbox_aero.study_app import (
    cards_screen,
    contract_screen,
    execution_screen,
    freeze_screen,
    help_screen,
    navigation,
    page_style,
    profile_screen,
    reference_screen,
    results_screen,
    stage_navigation,
    start_screen,
    study_overview,
    study_session,
    substep_page,
)
from sandbox_aero.study_app.i18n import (
    LANGUAGE_KEY,
    LANGUAGES,
    PT_BR,
    language,
    language_from_address,
    t,
)
from sandbox_aero.study_app.substep_states import substep_states

PROTOTYPE_VERSION = "1.0.0"
# The screens that draw the parts of the sub-steps, by the screen key of the map.
SCREENS = {
    screen.KEY: screen.render
    for screen in (
        profile_screen,
        cards_screen,
        contract_screen,
        reference_screen,
        freeze_screen,
        execution_screen,
        results_screen,
    )
}
ASSETS = Path(__file__).parent / "assets"
LOGO, ICON = ASSETS / "haltsim-logo.svg", ASSETS / "haltsim-icon.svg"


def main() -> None:
    st.set_page_config(
        page_title=f"{t('app.name')} · {t('app.subtitle')}", page_icon=str(ICON), layout="wide"
    )
    page_style.apply_style()
    language_from_address()
    folder = study_session.open_folder()
    current = navigation.current()
    if folder is None and current not in (navigation.HOME, navigation.HELP):
        navigation.go_to(navigation.HOME)  # without a study, only Início and Help open
        current = navigation.current()
    if folder is None:
        _top_bar()
        progress, states, unsaved_notice = (), {}, None
    else:
        progress, states, unsaved_notice = _sidebar(folder, current)
    page_style.set_document_language(language())
    if folder is not None and states and navigation.substep(current) is not None:
        study_overview.remember(folder, current)
    navigation.clear_unsaved()
    if current == navigation.HELP:
        help_screen.render()
    elif current == navigation.HOME:
        start_screen.render()
    else:
        _substep(current, progress)
    if unsaved_notice is not None and navigation.has_unsaved():
        unsaved_notice.warning(t("nav.unsaved"), icon=":material/edit_note:")
    if folder is None:
        st.caption(f"{t('app.version', version=PROTOTYPE_VERSION)} · {t('app.local_only')}")


def _top_bar() -> None:
    """Without an open study there is no sidebar: the logo and the language sit on top."""
    with st.container(
        horizontal=True,
        horizontal_alignment="distribute",
        vertical_alignment="center",
        key="hs-topbar",
    ):
        navigation.go_button(navigation.HOME, t("nav.home"), key=page_style.HOME_KEY)
        _language_switch()


def _language_switch() -> None:
    st.segmented_control(
        t("nav.language"),
        tuple(LANGUAGES),
        format_func=LANGUAGES.get,
        key=LANGUAGE_KEY,
        default=PT_BR,
    )


def _sidebar(
    folder: Path, current: str
) -> tuple[tuple[StepState, ...], dict[str, str], DeltaGenerator]:
    """The logo, the language, the open study and the tree of its stages and sub-steps."""
    # The logo opens the start screen; its label names the app for a screen reader.
    with st.sidebar:
        navigation.go_button(navigation.HOME, t("nav.home"), key=page_style.HOME_KEY)
        st.caption(t("app.subtitle"))
        _language_switch()
    progress, states = _progress(folder)
    stages = stage_navigation.stage_states(progress)
    waits_for = stage_navigation.blocking(progress)
    stage_navigation.sidebar_tree(current, states, stages, waits_for)
    unsaved_notice = st.sidebar.empty()
    st.sidebar.caption(t("app.version", version=PROTOTYPE_VERSION))
    st.sidebar.caption(t("app.local_only"))
    return progress, states, unsaved_notice


def _substep(current: str, progress: tuple[StepState, ...]) -> None:
    """The stage stepper, the open sub-step and its footer."""
    if progress:
        stages = stage_navigation.stage_states(progress)
        stage_navigation.stepper(current, stages, stage_navigation.blocking(progress))
    step = navigation.substep(current)
    if step is None:
        return
    draft = substep_page.render(step, SCREENS[step.screen])
    if draft is not None:
        navigation.report_unsaved(draft.unsaved)
    substep_page.footer(current, draft)


def _progress(folder: Path) -> tuple[tuple[StepState, ...], dict[str, str]]:
    """Progress and sub-step states of the open study; empty for an unreadable study."""
    try:
        study = study_session.read_study(folder)
        folders = StudyFolders(folder.absolute())
        progress = study_progress(study.registry, study.approvals, folders)
        states = substep_states(study.registry, study.approvals, folders)
    except study_session.READ_ERRORS:
        st.sidebar.error(t("nav.unreadable"))
        return (), {}
    st.sidebar.caption(t("nav.open_study", name=folder.name))
    return progress, states


if __name__ == "__main__":
    main()
