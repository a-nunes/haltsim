"""T6 execution screen: pilot phase, main campaign, resume and evaluation."""

import streamlit as st

TITLE = "T6 Execução"


def render() -> None:
    st.title(TITLE)
    st.write(
        "Esta tela vai rodar a fase piloto, a campanha principal e a avaliação. "
        "Ela vai mostrar o log e o estado de cada rodada."
    )
