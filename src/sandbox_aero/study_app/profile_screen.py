"""T1 profile screen: campaign profile (A1) and Gate 1."""

import streamlit as st

TITLE = "T1 Perfil"


def render() -> None:
    st.title(TITLE)
    st.write(
        "Esta tela vai receber o perfil da campanha (A1). Ela vai conferir e aprovar o Gate 1."
    )
