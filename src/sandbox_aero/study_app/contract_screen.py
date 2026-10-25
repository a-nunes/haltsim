"""T3 contract screen: execution configuration and protocol items of the evidence contract (A3)."""

import streamlit as st

TITLE = "T3 Contrato"


def render() -> None:
    st.title(TITLE)
    st.write(
        "Esta tela vai receber a configuração de execução e os itens U01–U29 "
        "do contrato de evidência (A3)."
    )
