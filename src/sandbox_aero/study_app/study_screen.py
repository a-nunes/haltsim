"""T0 study screen: open, create or copy a study and show its state."""

from pathlib import Path
from typing import Any

import streamlit as st

from sandbox_aero.study.protocol_registry import create_study, load_registry, new_registry
from sandbox_aero.study.protocol_runs import StudyFolders
from sandbox_aero.study.study_progress import RESULTS, next_step, study_progress
from sandbox_aero.study_app import navigation, study_session
from sandbox_aero.study_app.i18n import t

KEY = "study"
REPOSITORY = Path(__file__).parents[3]
EXAMPLES = {
    "Estudo de demonstração": REPOSITORY / "examples" / "estudo-demonstracao.json",
    "Cenário 01": REPOSITORY / "examples" / "estudo-cenario-01.json",
}
WORK_FOLDER = REPOSITORY / "outputs" / "estudos"  # outside Git, so the freeze sees a clean tree


def render() -> None:
    st.title(navigation.title(KEY))
    study_session.show_flash()
    if study_session.open_folder() is not None:
        _show_state()
    open_tab, new_tab, copy_tab = st.tabs(["Abrir estudo", "Criar estudo novo", "Copiar exemplo"])
    with open_tab:
        folder = st.text_input("Pasta do estudo")
        if st.button("Abrir"):
            _open(folder)
    with new_tab:
        folder = st.text_input("Pasta nova", str(WORK_FOLDER / "novo-estudo"))
        if st.button("Criar estudo vazio"):
            _create(new_registry(), folder)
    with copy_tab:
        name = st.selectbox("Exemplo", tuple(EXAMPLES))
        folder = st.text_input("Pasta de trabalho nova", str(WORK_FOLDER / EXAMPLES[name].stem))
        if st.button("Copiar exemplo"):
            _create(load_registry(EXAMPLES[name]), folder)


def _show_state() -> None:
    study = study_session.open_study()
    if study is None:
        return
    st.subheader(t("nav.open_study", name=study.folder.name))
    st.caption(str(study.folder))
    progress = study_progress(
        study.registry, study.approvals, StudyFolders(study.folder.absolute())
    )
    st.table(
        [
            {
                t("progress.step"): navigation.title(step.step),
                t("progress.stage"): navigation.stage_label(step.step),
                t("progress.state"): t(f"state.{step.state}"),
            }
            for step in progress
        ]
    )
    following = next_step(progress)
    if following is None:
        st.success(t("progress.complete", title=navigation.title(RESULTS)))
        return
    title = navigation.title(following.step)
    st.info(t("progress.next", title=title, stage=navigation.stage_label(following.step)))
    navigation.go_button(following.step, t("progress.go", title=title), type="primary")


def _open(text: str) -> None:
    if not text.strip():
        st.error("Informe a pasta do estudo.")
        return
    folder = Path(text).expanduser()
    try:
        study_session.read_study(folder)
    except study_session.READ_ERRORS as error:
        st.error(study_session.read_error(folder, error))
        return
    st.session_state[study_session.STUDY_DIR] = str(folder)
    study_session.flash(f"Estudo aberto: {folder}.")


def _create(registry: dict[str, Any], text: str) -> None:
    if not text.strip():
        st.error("Informe a pasta nova.")
        return
    folder = Path(text).expanduser()
    try:
        create_study(registry, folder)
    except ValueError as error:
        st.error(str(error))
        return
    st.session_state[study_session.STUDY_DIR] = str(folder)
    study_session.flash(f"Estudo criado em {folder}.")
