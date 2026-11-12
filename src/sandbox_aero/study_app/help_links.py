"""Links from a reference to the methodology ("v1.0, §7.1") to the Help item at that section.

A link is a page address: ``?passo=help&secao=7.1``, plus the open study and the language,
so the Help opens in a new tab with the same study and language and the form in the
first tab keeps its edits.
"""

import re
from urllib.parse import urlencode

import streamlit as st

from sandbox_aero.study_app import navigation
from sandbox_aero.study_app.i18n import LANGUAGE_QUERY, language

SECTION_QUERY = "secao"  # page address parameter with the section of the methodology
SECTION = re.compile(r"§\s?(\d+(?:\.\d+)?)")
STUDY_QUERY = "estudo"  # the same parameter as study_session.STUDY_QUERY


def help_url(section: str) -> str:
    """Page address of the Help item at ``section`` (for example, "7.1")."""
    query = {navigation.SUBSTEP_QUERY: navigation.HELP, SECTION_QUERY: section}
    if study := st.query_params.get(STUDY_QUERY):
        query[STUDY_QUERY] = study
    query[LANGUAGE_QUERY] = language()
    return f"?{urlencode(query)}"


def linked_sections(text: str) -> str:
    """``text`` with each section reference (§7.1) as a Markdown link to the Help."""
    return SECTION.sub(lambda match: f"[§{match[1]}]({help_url(match[1])})", text)
