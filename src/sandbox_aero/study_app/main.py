"""Composition root and sidebar navigation of the methodology assistant."""

import streamlit as st

from sandbox_aero.study.protocol_freeze import ABSENT, INVALID, VALID, approval_status
from sandbox_aero.study_app import (
    cards_screen,
    contract_screen,
    execution_screen,
    freeze_screen,
    profile_screen,
    reference_screen,
    results_screen,
    study_screen,
    study_session,
)

APP_TITLE = "HaltSim — assistente da metodologia"
PROTOTYPE_VERSION = "0.1.0"
SCREENS = {
    screen.TITLE: screen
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
# The screen where each Gate is approved, and the icon of each approval state.
GATE_SCREENS = {profile_screen.TITLE: 1, cards_screen.TITLE: 2, reference_screen.TITLE: 3}
STATE_ICONS = {
    VALID: ":material/check_circle:",
    INVALID: ":material/error:",
    ABSENT: ":material/pending:",
}


def main() -> None:
    st.set_page_config(page_title=APP_TITLE, layout="wide")
    st.sidebar.title(APP_TITLE)
    status = _gate_status()
    choice = st.sidebar.radio(
        "Tela",
        tuple(SCREENS),
        format_func=lambda title: _with_icon(title, status),
        key="screen",  # a key keeps the chosen screen when an icon changes
    )
    st.sidebar.caption(f"Versão do protótipo: {PROTOTYPE_VERSION}")
    st.sidebar.warning("Protótipo local. Ele roda só nesta máquina.")
    SCREENS[choice].render()


def _gate_status() -> dict[int, str]:
    """Approval state of each Gate of the open study; empty when no study can be read."""
    folder = study_session.open_folder()
    if folder is None:
        return {}
    try:
        study = study_session.read_study(folder)
    except study_session.READ_ERRORS:
        st.sidebar.error("O estudo aberto não pode ser lido. A tela T0 Estudo mostra o erro.")
        return {}
    st.sidebar.caption(f"Estudo aberto: {folder}")
    return approval_status(study.registry, study.approvals)


def _with_icon(title: str, status: dict[int, str]) -> str:
    gate = GATE_SCREENS.get(title)
    if gate not in status:
        return title
    return f"{title} {STATE_ICONS[status[gate]]}"


if __name__ == "__main__":
    main()
