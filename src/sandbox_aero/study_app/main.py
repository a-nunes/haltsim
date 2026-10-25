"""Composition root and sidebar navigation of the methodology assistant."""

import streamlit as st

from sandbox_aero.study_app import (
    cards_screen,
    contract_screen,
    execution_screen,
    freeze_screen,
    profile_screen,
    reference_screen,
    results_screen,
    study_screen,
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


def main() -> None:
    st.set_page_config(page_title=APP_TITLE, layout="wide")
    st.sidebar.title(APP_TITLE)
    choice = st.sidebar.radio("Tela", tuple(SCREENS))
    st.sidebar.caption(f"Versão do protótipo: {PROTOTYPE_VERSION}")
    st.sidebar.warning("Protótipo local. Ele roda só nesta máquina.")
    SCREENS[choice].render()


if __name__ == "__main__":
    main()
