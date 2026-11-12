"""Composition root of the methodology assistant: sidebar tree, stepper and sub-step."""

from html import escape
from pathlib import Path

import streamlit as st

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
    study_screen,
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

PROTOTYPE_VERSION = "0.3.0"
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
    st.logo(str(LOGO), icon_image=str(ICON), size="large")
    # The logo image carries the name; this text gives it to a screen reader.
    st.sidebar.html(f'<p class="hs-sr-only">{escape(t("app.name"))}</p>')
    st.sidebar.caption(t("app.subtitle"))
    language_from_address()
    st.sidebar.segmented_control(
        t("nav.language"),
        tuple(LANGUAGES),
        format_func=LANGUAGES.get,
        key=LANGUAGE_KEY,
        default=PT_BR,
    )
    page_style.set_document_language(language())
    current = navigation.current()
    progress, states = _progress()
    stages = stage_navigation.stage_states(progress)
    waits_for = stage_navigation.blocking(progress)
    stage_navigation.sidebar_tree(current, states, stages, waits_for)
    unsaved_notice = st.sidebar.empty()
    st.sidebar.caption(t("app.version", version=PROTOTYPE_VERSION))
    st.sidebar.caption(t("app.local_only"))
    navigation.clear_unsaved()
    if current == navigation.HELP:
        help_screen.render()
        return
    if progress:
        stage_navigation.stepper(current, stages, waits_for)
    step = navigation.substep(current)
    if step is None:
        study_screen.render(states, stages, waits_for)
        draft = None
    else:
        draft = substep_page.render(step, SCREENS[step.screen])
    if draft is not None:
        navigation.report_unsaved(draft.unsaved)
    if navigation.has_unsaved():
        unsaved_notice.warning(t("nav.unsaved"), icon=":material/edit_note:")
    substep_page.footer(current, draft)


def _progress() -> tuple[tuple[StepState, ...], dict[str, str]]:
    """Progress and sub-step states of the open study; empty without a readable study."""
    folder = study_session.open_folder()
    if folder is None:
        return (), {}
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
