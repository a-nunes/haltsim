"""T0 study screen: open, create or copy a study and show its state."""

import streamlit as st

TITLE = "T0 Estudo"


def render() -> None:
    st.title(TITLE)
    st.write(
        "Esta tela vai abrir, criar ou copiar um estudo. "
        "Ela vai mostrar a etapa atual e o próximo passo."
    )
