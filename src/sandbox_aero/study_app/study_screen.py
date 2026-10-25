"""T0 study screen: open, create or copy a study and show its state."""

from pathlib import Path
from typing import Any

import streamlit as st

from sandbox_aero.study.protocol_freeze import GATE_CHECKS, VALID, approval_status
from sandbox_aero.study.protocol_registry import create_study, load_registry, new_registry
from sandbox_aero.study_app import (
    cards_screen,
    contract_screen,
    freeze_screen,
    profile_screen,
    reference_screen,
    study_session,
)

TITLE = "T0 Estudo"
REPOSITORY = Path(__file__).parents[3]
EXAMPLES = {
    "Estudo de demonstração": REPOSITORY / "examples" / "estudo-demonstracao.json",
    "Cenário 01": REPOSITORY / "examples" / "estudo-cenario-01.json",
}
WORK_FOLDER = REPOSITORY / "outputs" / "estudos"  # outside Git, so the freeze sees a clean tree
# Next step by the first Gate without a valid approval; None means Gates 1–3 are valid.
NEXT_STEPS = {
    1: f"na Etapa 1: preencha o perfil (A1) e aprove o Gate 1 na tela {profile_screen.TITLE}.",
    2: f"na Etapa 2: preencha os cartões (A2) e aprove o Gate 2 na tela {cards_screen.TITLE}.",
    3: f"na Etapa 3: preencha o contrato (A3) na tela {contract_screen.TITLE} e aprove o "
    f"Gate 3 na tela {reference_screen.TITLE}.",
    None: f"na Etapa 3: congele o A3 na tela {freeze_screen.TITLE}.",
}


def render() -> None:
    st.title(TITLE)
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
    st.subheader(f"Estudo aberto: {study.folder}")
    status = approval_status(study.registry, study.approvals)
    st.table(
        [
            {
                "Gate": f"Gate {gate}",
                "Aprovação": status[gate],
                "Pendências": len(check(study.registry)),
            }
            for gate, check in GATE_CHECKS.items()
        ]
    )
    next_gate = next((gate for gate, state in status.items() if state != VALID), None)
    st.info(f"Próximo passo, {NEXT_STEPS[next_gate]}")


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
