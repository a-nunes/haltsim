"""T4 reference screen: per-condition reference r and Gate 3."""

import streamlit as st

TITLE = "T4 Referência e Gate 3"


def render() -> None:
    st.title(TITLE)
    st.write(
        "Esta tela vai rodar a referência r das condições sem r. "
        "Ela vai conferir e aprovar o Gate 3."
    )
