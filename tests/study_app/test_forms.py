from streamlit.testing.v1 import AppTest


def draw_cost_unit_as(item_class):
    """App that draws the A1.08 field with the given item class."""
    from dataclasses import replace

    from sandbox_aero.study.protocol_schema import A1_FIELDS, ItemClass
    from sandbox_aero.study_app.forms import field_input

    spec = next(spec for spec in A1_FIELDS if spec.id == "A1.08")
    field_input(replace(spec, item_class=ItemClass(item_class)), "Execuções", None, key="field")


def test_an_automatic_field_is_read_only_and_has_no_justification():
    app = AppTest.from_function(draw_cost_unit_as, args=("automático",)).run()
    assert not app.exception
    (value,) = app.text_area
    assert value.label == "A1.08 Custo"
    assert value.value == "Execuções"
    assert value.disabled
    assert "Classe: automático · v0.3 §5.1" in [caption.value for caption in app.caption]


def test_a_decision_field_is_editable_and_asks_for_its_justification():
    app = AppTest.from_function(draw_cost_unit_as, args=("decisão",)).run()
    assert not app.exception
    value, justification = app.text_area
    assert not value.disabled
    assert justification.label == "Justificativa: A1.08 Custo"
    assert not justification.disabled
    examples = [caption.value for caption in app.caption if caption.value.startswith("Exemplo")]
    assert examples == [
        "Exemplo do cenário 01: Execuções do cenário realizadas na campanha, "
        "inclusive as auxiliares."
    ]
