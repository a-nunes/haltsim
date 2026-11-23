from streamlit.testing.v1 import AppTest


def draw_ceiling_as(item_class):
    """App that draws the A1.08 field (Teto) with the given item class."""
    from dataclasses import replace

    from sandbox_aero.study.protocol_schema import A1_FIELDS, ItemClass
    from sandbox_aero.study_app.forms import field_input

    spec = next(spec for spec in A1_FIELDS if spec.id == "A1.08")
    field_input(
        replace(spec, item_class=ItemClass(item_class)),
        "Avaliar no teto.",
        None,
        key="field",
        required=item_class == "decisão",
    )


def test_an_automatic_field_is_read_only_and_has_no_justification():
    app = AppTest.from_function(draw_ceiling_as, args=("automático",)).run()
    assert not app.exception
    (name,) = app.markdown
    (value,) = app.text_area
    assert name.value == "**Teto**" and value.label == "Teto"  # the name, without the code
    assert value.value == "Avaliar no teto."
    assert value.disabled
    # The code, the type, the section and the example sit in the help tooltip.
    assert "Item A1.08 · Tipo: automático · metodologia v1.0, [§7.1](" in name.proto.help
    assert "passo=help&secao=7.1" in name.proto.help  # the section opens the Help
    assert not app.caption


def test_a_decision_field_is_editable_and_asks_for_its_justification():
    app = AppTest.from_function(draw_ceiling_as, args=("decisão",)).run()
    assert not app.exception
    value, justification = app.text_area
    # A required field ends with "*", and so does the justification of its decision.
    assert app.markdown[0].value == "**Teto** *"
    assert justification.label == "Justificativa *"
    assert not value.disabled and not justification.disabled
    assert app.markdown[0].proto.help.endswith(
        "Exemplo do consumo de combustível: Avaliar o critério antes do teto, inclusive em "
        "300. Sem atendimento, registrar n_max_reached e preservar a estimativa e o "
        "intervalo observado."
    )


def draw_eligibility(value):
    """App that draws the A2.06 boolean decision and writes the value it returns."""
    import streamlit as st

    from sandbox_aero.study.protocol_schema import CARD_FIELDS
    from sandbox_aero.study_app.forms import field_input

    spec = next(spec for spec in CARD_FIELDS if spec.id == "A2.06")
    st.write(repr(field_input(spec, value, None, key="field")[0]))


def test_an_unanswered_boolean_decision_stays_absent_and_an_answer_is_kept():
    app = AppTest.from_function(draw_eligibility, args=(None,)).run()
    assert not app.exception
    assert app.selectbox[0].value is None
    assert app.markdown[-1].value == "None"
    app.selectbox[0].set_value(False).run()
    assert app.markdown[-1].value == "False"


def draw_protocol_field(key, value):
    """App that draws one A3 protocol field and writes the value it returns."""
    import streamlit as st

    from sandbox_aero.study.protocol_schema import PROTOCOL_FIELDS
    from sandbox_aero.study_app.forms import field_input

    spec = next(spec for spec in PROTOCOL_FIELDS if spec.key == key)
    st.write(repr(field_input(spec, value, None, key="field")[0]))


def test_a_list_of_integers_is_one_text_and_an_item_that_is_not_a_number_stays_for_the_check():
    app = AppTest.from_function(draw_protocol_field, args=("used_seed_purposes", [0, 1, 4])).run()
    assert not app.exception
    (text,) = app.text_input
    assert (text.label, text.value) == (
        "Sementes: propósitos de semente já usados",
        "0; 1; 4",
    )
    assert app.markdown[-1].value == "[0, 1, 4]"
    text.set_value("0; 3; x").run()
    assert app.markdown[-1].value == "[0, 3, 'x']"
    text.set_value(" ").run()
    assert app.markdown[-1].value == "[]"


def test_a_list_of_mappings_grows_from_its_empty_item():
    amendment = {"date": "2026-10-25", "change": "c", "reason": "r", "decision": "d"}
    app = AppTest.from_function(draw_protocol_field, args=("amendments", [amendment])).run()
    assert not app.exception
    # The date is a short value on one line; the other parts are prose in text areas.
    assert [line.value for line in app.text_input] == ["2026-10-25", ""]
    assert [area.value for area in app.text_area] == ["c", "r", "d", "", "", ""]
    assert app.markdown[-1].value == repr([amendment])
    app.text_input[1].set_value("2026-10-26").run()
    assert app.markdown[-1].value == repr([amendment, {"date": "2026-10-26"}])
