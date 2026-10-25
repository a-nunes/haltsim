"""T7 results screen: A4, A5, expectations versus results (U26) and methodology assessment (U29)."""

import streamlit as st

TITLE = "T7 Resultados"


def render() -> None:
    st.title(TITLE)
    st.write(
        "Esta tela vai mostrar o A4, o A5, as expectativas contra os resultados (U26) "
        "e a avaliação da metodologia (U29)."
    )
