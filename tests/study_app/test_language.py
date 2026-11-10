import re

import pytest
from streamlit.testing.v1 import AppTest

from sandbox_aero.study_app import catalog_en, catalog_pt_br

# Terms the dissertation retires (issues/refactor-ui/termos-dissertacao.md); none shows.
RETIRED_PT = ("cartão", "cartões", "régua", "baseline", "classe t", "classe:", "a3 congelado")
RETIRED_EN = ("card", "baseline", "checkpoint", "class t", "protocol version")


def show_formatted():
    """App that writes a number, a date with time, a date and a path in the session language."""
    from pathlib import Path

    import streamlit as st

    from sandbox_aero.study_app.formatting import date_time, number, study_path

    st.write(number(1114.72))
    st.write(number(4800))
    st.write(number(0.5, decimals=1))
    st.write(date_time("2026-11-10T14:32:05.123456"))
    st.write(date_time("2026-10-25"))
    st.write(study_path(Path("/estudo/rodadas/campanha-1"), Path("/estudo")))


@pytest.mark.parametrize(
    ("language", "expected"),
    [
        ("pt-BR", ["1.114,72", "4.800", "0,5", "10/11/2026 14:32", "25/10/2026"]),
        ("en", ["1,114.72", "4,800", "0.5", "2026-11-10 14:32", "2026-10-25"]),
    ],
)
def test_numbers_and_dates_follow_the_language_and_paths_are_relative_to_the_study(
    language, expected
):
    app = AppTest.from_function(show_formatted)
    app.session_state["language"] = language
    app.run()
    assert not app.exception
    assert [element.value for element in app.markdown] == [*expected, "rodadas/campanha-1"]


def test_both_catalogs_have_the_same_keys_and_the_same_placeholders():
    assert set(catalog_en.MESSAGES) == set(catalog_pt_br.MESSAGES)
    for key, text in catalog_pt_br.MESSAGES.items():
        names = set(re.findall(r"\{(\w+)\}", text))
        assert names == set(re.findall(r"\{(\w+)\}", catalog_en.MESSAGES[key])), key


def test_no_catalog_text_uses_a_retired_term():
    for text in catalog_pt_br.MESSAGES.values():
        assert not [term for term in RETIRED_PT if term in text.lower()], text
    for text in catalog_en.MESSAGES.values():
        assert not [term for term in RETIRED_EN if term in text.lower()], text
