"""Interface language: Brazilian Portuguese by default, English as an option.

A message has one key and one text per language. A key missing in a catalog falls back to
Portuguese, so a screen never shows a bare key. The Portuguese texts of the artifact schema
live in the core; ``schema_text`` gives their English version from the app catalog.
"""

import streamlit as st

from sandbox_aero.study_app import catalog_en, catalog_pt_br, catalog_schema_en

PT_BR, EN = "pt-BR", "en"
LANGUAGES = {PT_BR: "Português", EN: "English"}
CATALOGS = {PT_BR: catalog_pt_br.MESSAGES, EN: catalog_en.MESSAGES}
SCHEMA_CATALOGS = {EN: catalog_schema_en.MESSAGES}
LANGUAGE_KEY = "language"
LANGUAGE_QUERY = "idioma"  # page address parameter of a Help link opened in a new tab


def language() -> str:
    chosen = st.session_state.get(LANGUAGE_KEY, PT_BR)
    return chosen if chosen in CATALOGS else PT_BR


def language_from_address() -> None:
    """A new session opened by a Help link takes the language of the page address."""
    chosen = st.query_params.get(LANGUAGE_QUERY)
    if LANGUAGE_KEY not in st.session_state and chosen in CATALOGS:
        st.session_state[LANGUAGE_KEY] = chosen


def t(key: str, **values: object) -> str:
    """Text of ``key`` in the session language, filled with ``values``."""
    text = CATALOGS[language()].get(key) or catalog_pt_br.MESSAGES[key]
    return text.format(**values) if values else text


def known(key: str) -> bool:
    """Whether the catalogs have ``key``; an optional text checks it before ``t``."""
    return key in catalog_pt_br.MESSAGES


def schema_text(key: str, portuguese: str) -> str:
    """A schema text in the session language; ``portuguese`` is the text of the core."""
    return SCHEMA_CATALOGS.get(language(), {}).get(key) or portuguese
