"""Study screen: start from the demonstration study, open a study and show its progress."""

from pathlib import Path
from typing import Any

import streamlit as st

from sandbox_aero.study.protocol_registry import (
    create_study,
    free_study_folder,
    load_registry,
    new_registry,
    study_folders_in,
)
from sandbox_aero.study.study_progress import DONE, PENDING
from sandbox_aero.study_app import navigation, stage_navigation, study_session, substeps
from sandbox_aero.study_app.i18n import t
from sandbox_aero.study_app.substep_states import next_substep

KEY = "study"
REPOSITORY = Path(__file__).parents[3]
DEMO = "demo"
EXAMPLES = {
    DEMO: REPOSITORY / "examples" / "estudo-demonstracao.json",
    "fuel": REPOSITORY / "examples" / "estudo-cenario-01.json",
}
WORK_FOLDER = REPOSITORY / "outputs" / "estudos"  # outside Git, so the freeze sees a clean tree
NEW_STUDY = "novo-estudo"
STAGES = (1, 2, 3, 4, 5)


def render(states: dict[str, str], stages: dict[int, str], waits_for: int | None) -> None:
    """The study item; ``states`` are the sub-step states of the open study.

    ``stages`` are the stage states of the stepper; ``waits_for`` is the stage that a
    waiting stage waits for.
    """
    st.title(navigation.name(KEY))
    study_session.show_flash()
    folder = study_session.open_folder()
    if folder is None:
        _start()
    else:
        _show_open(folder, states, stages, waits_for)


def _start() -> None:
    """No study open: what HaltSim does, the demonstration copy and the known studies."""
    st.write(t("study.intro"))
    st.markdown(
        "\n".join(
            [t("study.stages"), ""] + [f"{number}. {t(f'stage.{number}')}" for number in STAGES]
        )
    )
    _copy_demo_button(type="primary")
    st.caption(t("study.copy_demo_help", folder=WORK_FOLDER))
    _study_list()
    with st.expander(t("study.other_options")):
        _other_options()


def _show_open(
    folder: Path, states: dict[str, str], stages: dict[int, str], waits_for: int | None
) -> None:
    st.header(t("nav.open_study", name=folder.name))
    st.caption(str(folder))
    study = study_session.open_study()
    if study is not None and states:
        _show_progress(states, stages, waits_for)
    if st.button(t("study.close"), key="study.close"):
        study_session.close_study()
        study_session.flash(t("study.closed", name=folder.name))
    with st.expander(t("study.switch")):
        _copy_demo_button()
        _study_list()
        _other_options()


def _show_progress(states: dict[str, str], stages: dict[int, str], waits_for: int | None) -> None:
    """Done sub-steps and the state of each stage, then the first sub-step not done.

    The state of a stage is the one of the stepper. A stage after an open stage waits
    for it: its done sub-steps do not count as done.
    """
    rows = []
    for stage in substeps.STAGES:
        done = sum(states.get(step.key) == DONE for step in stage.substeps)
        state = stages.get(stage.number, PENDING)
        rows.append(
            {
                t("progress.stage"): f"{stage.number}. {t(f'stage.{stage.number}')}",
                t("progress.done"): t("progress.count", done=done, size=len(stage.substeps)),
                t("progress.state"): stage_navigation.state_words(state, waits_for),
            }
        )
    st.table(rows)
    following = next_substep(states)
    if following is None:
        last = navigation.all_substeps()[-1].key
        st.success(t("progress.complete", title=navigation.label(last)))
        return
    title = navigation.label(following.key)
    stage = navigation.stage_of(following.key) or 0
    st.info(t("progress.next", title=title, stage=navigation.stage_label(stage)))
    navigation.go_button(following.key, t("progress.go", title=title), type="primary")


def _copy_demo_button(**kwargs: Any) -> None:
    if st.button(t("study.copy_demo"), key="study.copy_demo", **kwargs):
        demo = EXAMPLES[DEMO]
        _create(load_registry(demo), free_study_folder(WORK_FOLDER, demo.stem))


def _study_list() -> None:
    st.markdown(f"**{t('study.list')}**")
    folders = study_folders_in(WORK_FOLDER)
    if not folders:
        st.caption(t("study.list_empty"))
        return
    for folder in folders:
        if st.button(folder.name, key=f"study.list.{folder.name}", icon=":material/folder_open:"):
            _open(folder)


def _other_options() -> None:
    st.markdown(f"**{t('study.open_path')}**")
    text = st.text_input(t("study.folder"), key="study.open.folder")
    if st.button(t("study.open"), key="study.open"):
        if text.strip():
            _open(Path(text))
        else:
            st.error(t("study.folder_missing"))
    st.markdown(f"**{t('study.new')}**")
    text = st.text_input(
        t("study.new_folder"), str(free_study_folder(WORK_FOLDER, NEW_STUDY)), key="study.new"
    )
    if st.button(t("study.create_empty"), key="study.create_empty"):
        _create_at(new_registry(), text)
    st.markdown(f"**{t('study.copy_example')}**")
    example = st.selectbox(
        t("study.example"),
        tuple(EXAMPLES),
        format_func=lambda key: t(f"study.example.{key}"),
        key="study.example",
    )
    stem = EXAMPLES[example].stem
    text = st.text_input(
        t("study.copy_folder"),
        str(free_study_folder(WORK_FOLDER, stem)),
        key=f"study.copy_folder.{example}",
    )
    if st.button(t("study.copy"), key="study.copy"):
        _create_at(load_registry(EXAMPLES[example]), text)


def _open(folder: Path) -> None:
    folder = folder.expanduser()
    try:
        study_session.read_study(folder)
    except study_session.READ_ERRORS as error:
        st.error(study_session.read_error(folder, error))
        return
    study_session.set_open_folder(folder)
    study_session.flash(t("study.opened", name=folder.name))


def _create_at(registry: dict[str, Any], text: str) -> None:
    if not text.strip():
        st.error(t("study.new_folder_missing"))
        return
    _create(registry, Path(text).expanduser())


def _create(registry: dict[str, Any], folder: Path) -> None:
    try:
        create_study(registry, folder)
    except ValueError:
        st.error(t("study.folder_exists", folder=folder))
        return
    study_session.set_open_folder(folder)
    study_session.flash(t("study.created", name=folder.name))
