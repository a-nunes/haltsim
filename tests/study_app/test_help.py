from pathlib import Path

from streamlit.testing.v1 import AppTest

from sandbox_aero.study_app.help_screen import METHODOLOGY, methodology_sections

MAIN = Path(__file__).parents[2] / "src" / "sandbox_aero" / "study_app" / "main.py"


def test_the_methodology_splits_into_its_numbered_sections_without_losing_text():
    text = METHODOLOGY.read_text(encoding="utf-8")
    preamble, sections = methodology_sections(text)
    numbers = [section.number for section in sections]
    assert numbers[:3] == ["1", "2", "3"] and "7.1" in numbers and "14" in numbers
    assert next(s for s in sections if s.number == "7.1").title == "7.1 Perfil da campanha (A1)"
    assert preamble.startswith("# Metodologia")
    # Every line of the document is in the preamble, a heading or a section body.
    kept = "\n".join([preamble, *(f"{s.title}\n{s.body}" for s in sections)])
    words = [word for word in text.split() if not set(word) <= {"#"}]
    assert all(word.rstrip(".") in kept for word in words)


def help_at(section, language=None):
    app = AppTest.from_file(str(MAIN), default_timeout=30)
    app.query_params["passo"] = "help"
    app.query_params["secao"] = section
    if language is not None:
        app.query_params["idioma"] = language
    return app.run()


def test_a_section_link_opens_the_help_at_that_section():
    app = help_at("7.1")
    assert not app.exception
    assert app.main.title[0].value == "Ajuda: metodologia"
    assert app.selectbox(key="help.section").value == "7.1"
    opened = [e for e in app.main.expander if e.proto.expanded]
    assert [e.label for e in opened] == ["§7 Artefatos"]
    assert any(m.value.startswith("#### 7.1 Perfil da campanha (A1)") for m in app.markdown)
    assert not app.main.info  # the text is in Portuguese, like the interface


def test_the_help_in_english_says_once_that_the_text_is_in_portuguese():
    app = help_at("10", language="en")
    assert not app.exception
    assert app.main.title[0].value == "Help: methodology"
    assert [info.value for info in app.main.info] == ["The methodology text is in Portuguese."]
