from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from sandbox_aero.study.protocol_freeze import APPROVALS_FILE
from sandbox_aero.study.protocol_registry import REGISTRY_FILE, create_study, load_registry

ROOT = Path(__file__).parents[2]
MAIN = ROOT / "src" / "sandbox_aero" / "study_app" / "main.py"
DEMO = ROOT / "examples" / "estudo-demonstracao.json"
COMPATIBILITY = "Compatibilidade preliminar (A2.05)"
COMPATIBILITY_WHY = f"Justificativa: {COMPATIBILITY}"


@pytest.fixture
def demo(tmp_path):
    folder = tmp_path / "demo"
    create_study(load_registry(DEMO), folder)
    return folder


def t2(folder):
    app = AppTest.from_file(str(MAIN), default_timeout=30)
    app.session_state["screen"] = "cards"
    app.session_state["study_dir"] = str(folder)
    return app.run()


def by_label(widgets, label):
    return next(widget for widget in widgets if widget.label == label)


def texts(elements):
    return [element.value for element in elements]


def saved_labels(folder):
    cards = load_registry(folder / REGISTRY_FILE)["a2"]["metodos"]
    return [card["identifier"]["label"] for card in cards]


def test_t2_lists_the_demonstration_cards_in_order_and_gate_2_has_no_pending(demo):
    app = t2(demo)
    cards = app.table[0].value
    assert cards["Rótulo"].tolist() == saved_labels(demo)
    assert set(cards["Estado"]) == {"ok"}
    # Card 1 is chow_robbins: the core gives its parameters, without the derived d.
    assert [field.label for field in app.number_input] == [
        "Tamanho do estágio inicial (pilot_size)",
        "Nível de confiança (confidence_level)",
    ]
    assert not app.main.warning  # an unchanged card has no unsaved change
    by_label(app.button, "Conferir Gate 2").click().run()
    assert not app.exception
    assert any("0 pendências" in text for text in texts(app.success))


def test_t2_new_eligible_naive_fwci_card_without_justification_gives_pending_a2_05(demo):
    app = t2(demo)
    by_label(app.selectbox, "Método da ficha nova").set_value("naive_fwci")
    by_label(app.button, "Incluir ficha").click().run()
    assert app.table[0].value["Método"].tolist()[-1] == "Naive FWCI"  # the name, not the code
    assert [field.label for field in app.number_input] == [
        "n_min",
        "Tamanho do lote (batch_size)",
        "Semi-largura relativa alvo ε (relative_epsilon)",
        "Nível de confiança (confidence_level)",
    ]
    by_label(app.selectbox, "Elegibilidade para a declaração de adequação (A2.06)").set_value(True)
    by_label(app.selectbox, COMPATIBILITY).set_value("compativel")
    by_label(app.button, "Salvar").click().run()
    card = load_registry(demo / REGISTRY_FILE)["a2"]["metodos"][-1]
    assert (card["eligible_for_a5"], card["compatibility"]) == (True, "compativel")
    assert card["parameters"] is None  # empty parameters stay absent
    by_label(app.button, "Conferir Gate 2").click().run()
    assert not app.exception
    assert any(
        "**A2.05**: naive_fwci: Falta a justificativa da decisão" in text
        for text in texts(app.markdown)
    )


def test_t2_incompatible_card_needs_a_reason_and_is_then_excluded(demo):
    app = t2(demo)
    by_label(app.selectbox, COMPATIBILITY).set_value("incompativel_com_perfil")
    by_label(app.text_area, COMPATIBILITY_WHY).set_value("")
    by_label(app.button, "Salvar").click().run()
    by_label(app.button, "Conferir Gate 2").click().run()
    assert any("**A2.05**: C03: Falta a justificativa" in text for text in texts(app.markdown))
    reason = "O perfil pede precisão relativa, e o C03 controla a precisão absoluta."
    by_label(app.text_area, COMPATIBILITY_WHY).set_value(reason)
    by_label(app.button, "Salvar").click().run()
    assert not app.exception
    methods, excluded = (table.value for table in app.table[-2:])
    assert "C03" not in methods["Rótulo"].tolist()
    assert excluded[["Rótulo", "Motivo"]].values.tolist() == [["C03", reason]]


def test_t2_moves_and_removes_a_card_in_the_registry(demo):
    app = t2(demo)
    by_label(app.button, "Descer").click().run()
    assert saved_labels(demo) == ["Naive", "C03", "AsaPy-inspired", "Fixed"]
    assert by_label(app.text_input, "Rótulo").value == "C03"  # the moved card stays in edition
    assert by_label(app.button, "Remover ficha").disabled
    by_label(app.checkbox, "Confirmo a remoção da ficha C03").check().run()
    by_label(app.button, "Remover ficha").click().run()
    assert not app.exception
    assert saved_labels(demo) == ["Naive", "AsaPy-inspired", "Fixed"]
    assert app.table[0].value["Rótulo"].tolist() == ["Naive", "AsaPy-inspired", "Fixed"]


def test_t2_approval_without_gate_1_shows_the_refusal_of_the_core(demo):
    app = t2(demo)
    by_label(app.text_input, "Nome de quem aprova").set_value("Teste")
    by_label(app.button, "Aprovar Gate 2").click().run()
    assert not app.exception
    assert any("Aprove antes o Gate 1" in text for text in texts(app.error))
    assert not (demo / APPROVALS_FILE).exists()
