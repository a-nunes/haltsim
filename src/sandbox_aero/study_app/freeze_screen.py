"""T5 freeze screen: freeze A3 with version and hash and show the manifest."""

import streamlit as st

TITLE = "T5 Congelamento"


def render() -> None:
    st.title(TITLE)
    st.write("Esta tela vai congelar o A3 com versão e hash. Ela vai mostrar o manifesto.")
