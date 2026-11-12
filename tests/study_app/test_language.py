import re
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from sandbox_aero.study.config import METHOD_ROLES, PROCEDURES
from sandbox_aero.study.protocol_registry import create_study, load_registry
from sandbox_aero.study.protocol_schema import (
    A1_FIELDS,
    CARD_FIELDS,
    COMPATIBILITY_VALUES,
    PROTOCOL_FIELDS,
    U_ITEMS,
)
from sandbox_aero.study_app import catalog_en, catalog_pt_br, catalog_schema_en

ROOT = Path(__file__).parents[2]
APP = ROOT / "src" / "sandbox_aero" / "study_app"
MAIN = APP / "main.py"
DEMO = ROOT / "examples" / "estudo-demonstracao.json"

# Terms the dissertation retires (issues/refactor-ui/termos-dissertacao.md); none shows.
RETIRED_PT = ("cartão", "cartões", "régua", "baseline", "classe t", "classe:", "a3 congelado")
RETIRED_EN = ("card", "baseline", "class t", "protocol version", "asapy-inspired")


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


def test_no_app_string_outside_the_catalogs_uses_a_retired_term():
    for path in APP.glob("*.py"):
        if path.name.startswith("catalog_"):
            continue
        for text in re.findall(r'"([^"\n]*)"', path.read_text(encoding="utf-8")):
            assert not [term for term in RETIRED_PT if term in text.lower()], (path.name, text)


def test_every_schema_text_and_every_stopping_method_has_its_names_in_both_languages():
    keys = set(catalog_schema_en.MESSAGES)
    for spec in (*A1_FIELDS, *CARD_FIELDS, *PROTOCOL_FIELDS):
        assert {f"field.{spec.id}.label", f"field.{spec.id}.help"} <= keys, spec.id
        for part in spec.parts:
            assert part.label == part.key or f"field.{spec.id}.part.{part.key}" in keys
    assert {f"item.{item.id}" for item in U_ITEMS} <= keys
    for catalog in (catalog_pt_br.MESSAGES, catalog_en.MESSAGES):
        for method in PROCEDURES:
            assert catalog[f"method.{method}.name"] and catalog[f"method.{method}.description"]
        for value in (*METHOD_ROLES, *COMPATIBILITY_VALUES):
            assert catalog[f"choice.{value}"]


def test_english_shows_the_profile_form_with_translated_names_and_help(tmp_path):
    folder = tmp_path / "demo"
    create_study(load_registry(DEMO), folder)

    def app_at(substep):
        app = AppTest.from_file(str(MAIN), default_timeout=30)
        app.session_state["language"] = "en"
        app.session_state["substep"] = substep
        app.session_state["study_dir"] = str(folder)
        return app.run()

    app = app_at("profile.decision")
    assert not app.exception
    labels = [area.label for area in app.text_area]
    assert labels[:2] == ["Supported decision", "Estimand"]
    assert "Justification *" in labels
    name = next(m for m in app.main.markdown if m.value == "**Supported decision** *")
    assert name.proto.help.startswith("State the external decision")
    assert "Item A1.01 · Type: free text · methodology v1.0, [§7.1](" in name.proto.help
    assert "idioma=en" in name.proto.help  # the Help link keeps the language
    assert [button.label for button in app.main.button] == [
        "Back",
        "Save draft",
        "Save and continue",
    ]
    app = app_at("profile.condition")
    mode = next(box for box in app.selectbox if box.label == "Mode *")
    assert mode.options == ["operational stop", "replay"]  # names, not codes
    app = app_at("profile.gate")
    assert app.main.title[0].value == "Gate 1 · sufficient profile"
    assert any("Gate 1 approval: absent" in info.value for info in app.info)


def show_method_choice():
    """App with the method select of a new sheet."""
    import streamlit as st

    from sandbox_aero.study.config import PROCEDURES
    from sandbox_aero.study_app.forms import option_label

    st.selectbox("Método", tuple(PROCEDURES), format_func=option_label)


def test_a_method_shows_its_name_and_a_one_line_description_not_its_code():
    app = AppTest.from_function(show_method_choice).run()
    (select,) = app.selectbox
    shown = select.options  # the texts on screen
    assert len(shown) == len(PROCEDURES) == 13
    assert "Naive FWCI — para no primeiro checkpoint" in "".join(shown)
    assert not [text for text in shown if text in PROCEDURES]
