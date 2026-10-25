"""T2 cards screen: method cards (A2) and Gate 2."""

import streamlit as st

TITLE = "T2 Cartões"


def render() -> None:
    st.title(TITLE)
    st.write(
        "Esta tela vai editar os cartões dos métodos (A2). Ela vai conferir e aprovar o Gate 2."
    )
