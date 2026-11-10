"""Interface language: Brazilian Portuguese by default, English as an option.

A message has one key and one text per language. A key missing in a catalog falls back to
Portuguese, so a screen never shows a bare key.
"""

import streamlit as st

from sandbox_aero.study_app import catalog_en, catalog_pt_br

PT_BR, EN = "pt-BR", "en"
LANGUAGES = {PT_BR: "Português", EN: "English"}
CATALOGS = {PT_BR: catalog_pt_br.MESSAGES, EN: catalog_en.MESSAGES}
LANGUAGE_KEY = "language"


def language() -> str:
    chosen = st.session_state.get(LANGUAGE_KEY, PT_BR)
    return chosen if chosen in CATALOGS else PT_BR


def t(key: str, **values: object) -> str:
    """Text of ``key`` in the session language, filled with ``values``."""
    text = CATALOGS[language()].get(key) or catalog_pt_br.MESSAGES[key]
    return text.format(**values) if values else text
