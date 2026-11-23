from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from sandbox_aero.study.protocol_freeze import APPROVALS_FILE
from sandbox_aero.study.protocol_registry import REGISTRY_FILE, create_study, load_registry

ROOT = Path(__file__).parents[2]
MAIN = ROOT / "src" / "sandbox_aero" / "study_app" / "main.py"
DEMO = ROOT / "examples" / "estudo-demonstracao.json"
COMPATIBILITY = "Compatibilidade preliminar"
ELIGIBILITY = "Elegibilidade para a declaração de adequação"


@pytest.fixture
def demo(tmp_path):
    folder = tmp_path / "demo"
    create_study(load_registry(DEMO), folder)
    return folder


def app_at(substep, folder):
    app = AppTest.from_file(str(MAIN), default_timeout=30)
    app.session_state["substep"] = substep
    app.session_state["study_dir"] = str(folder)
    return app.run()


def go(app, substep):
    app.session_state["substep"] = substep
    app.run()
    assert not app.exception


def by_label(widgets, label):
    """The widget named ``label``; a required (*) or optional mark is left out."""
    return next(widget for widget in widgets if unmarked(widget.label) == label)


def unmarked(label):
    return label.removesuffix(" *").removesuffix(" (opcional)").removesuffix(" (optional)")


def by_key(widgets, key):
    return next(widget for widget in widgets if widget.key == key)


def texts(elements):
    return [element.value for element in elements]


def saved_labels(folder):
    cards = load_registry(folder / REGISTRY_FILE)["a2"]["metodos"]
    return [card["identifier"]["label"] for card in cards]


def sheet_rows(app):
    """The bold first line of each sheet row: "1. C03 · Chow–Robbins"."""
    return [m.value for m in app.main.markdown if m.value.startswith("**") and " · " in m.value]


def test_t2_lists_the_demonstration_sheets_in_order_and_gate_2_has_no_pending(demo):
    app = app_at("cards.list", demo)
    rows = sheet_rows(app)
    assert [row.split("**")[1].split(". ", 1)[1] for row in rows] == saved_labels(demo)
    assert all("sem pendências" in c.value for c in app.main.caption if "Papel" in c.value)
    # Sheet 1 is chow_robbins: the core gives its parameters, without the derived d.
    go(app, "cards.parameters")
    assert [field.label for field in app.number_input] == [
        "Tamanho do estágio inicial *",  # no default: required
        "Nível de confiança (opcional)",  # a default of the procedure
    ]
    assert not app.main.warning  # an unchanged sheet has no unsaved change
    go(app, "cards.gate")
    assert any("O Gate 2 tem 0 pendências" in text for text in texts(app.success))


def test_t2_save_and_continue_waits_for_the_required_fields_and_a_draft_saves_anyway(demo):
    app = app_at("cards.list", demo)
    by_label(app.selectbox, "Método da ficha nova").set_value("naive_fwci")
    by_label(app.button, "Incluir ficha").click().run()
    assert sheet_rows(app)[-1] == "**5. naive_fwci** · Naive FWCI"  # the name, not the code
    go(app, "cards.parameters")  # the new sheet is the sheet in edition
    assert [unmarked(field.label) for field in app.number_input] == [
        "Tamanho mínimo",
        "Tamanho do lote",
        "Semi-largura relativa alvo ε",
        "Nível de confiança",
    ]
    by_label(app.selectbox, ELIGIBILITY).set_value(True)
    by_label(app.selectbox, COMPATIBILITY).set_value("compativel")
    by_label(app.button, "Salvar e seguir").click().run()
    # Nothing is saved and the step stays open; the missing fields are named in words.
    assert app.session_state["substep"] == "cards.parameters"
    assert load_registry(demo / REGISTRY_FILE)["a2"]["metodos"][-1]["compatibility"] is None
    (blocked,) = [e.value for e in app.main.error if e.value.startswith("O passo não foi salvo")]
    assert "Falta preencher o campo Parâmetros." in blocked
    assert "Falta a justificativa de Compatibilidade preliminar." in blocked
    assert "A2.05" not in blocked  # no item code
    by_label(app.button, "Salvar rascunho").click().run()
    assert app.session_state["substep"] == "cards.parameters"
    card = load_registry(demo / REGISTRY_FILE)["a2"]["metodos"][-1]
    assert (card["eligible_for_a5"], card["compatibility"]) == (True, "compativel")
    assert card["parameters"] is None  # empty parameters stay absent
    go(app, "cards.gate")
    expected = "- naive_fwci: Falta a justificativa do campo Compatibilidade preliminar."
    pending = next(m for m in app.markdown if m.value == expected)
    assert "Item A2.05" in pending.proto.help and "§7.2" in pending.proto.help
    assert "**2.3 Parâmetros, compatibilidade e elegibilidade**" in texts(app.markdown)
    assert by_label(app.button, "Abrir o passo 2.3").proto.type == "secondary"


def test_t2_incompatible_sheet_needs_a_reason_and_is_then_excluded(demo):
    app = app_at("cards.parameters", demo)
    by_label(app.selectbox, COMPATIBILITY).set_value("incompativel_com_perfil")
    app.text_area(key="a2.0.0.compatibility.why").set_value("")
    by_label(app.button, "Salvar rascunho").click().run()
    go(app, "cards.gate")
    expected = "- C03: Falta a justificativa do campo Compatibilidade preliminar."
    assert expected in texts(app.markdown)
    reason = "O perfil pede precisão relativa, e o C03 controla a precisão absoluta."
    go(app, "cards.parameters")
    app.text_area(key="a2.1.0.compatibility.why").set_value(reason)
    by_label(app.button, "Salvar e seguir").click().run()
    go(app, "cards.gate")
    methods, excluded = (table.value for table in app.table[-2:])
    assert "C03" not in methods["Rótulo"].tolist()
    assert excluded[["Rótulo", "Motivo"]].values.tolist() == [["C03", reason]]


def test_t2_moves_a_sheet_with_the_arrows_and_removes_it_after_a_confirmation(demo):
    app = app_at("cards.list", demo)
    assert by_label(app.button, "Subir a ficha C03").disabled  # the first sheet
    by_label(app.button, "Descer a ficha C03").click().run()
    assert saved_labels(demo) == ["Naive", "C03", "AsaPy-inspired", "Fixed"]
    by_key(app.button, "cards.remove.2").click().run()
    assert not app.exception
    assert saved_labels(demo) == ["Naive", "C03", "AsaPy-inspired", "Fixed"]  # only asked
    question = "Tem certeza? A ficha C03 sai do estudo"
    assert any(text.startswith(question) for text in texts(app.markdown))
    by_key(app.button, "cards.remove.cancel").click().run()
    assert saved_labels(demo) == ["Naive", "C03", "AsaPy-inspired", "Fixed"]
    by_key(app.button, "cards.remove.2").click().run()
    by_key(app.button, "cards.remove.confirm").click().run()
    assert not app.exception
    assert saved_labels(demo) == ["Naive", "AsaPy-inspired", "Fixed"]
    assert any("Ficha C03 removida." in text for text in texts(app.success))


def test_t2_approval_without_gate_1_shows_the_refusal_of_the_core(demo):
    app = app_at("cards.gate", demo)
    confirm = "Confirmo a aprovação do Gate 2 · comparabilidade e elegibilidade"
    by_label(app.checkbox, confirm).check()
    by_label(app.text_input, "Nome de quem aprova").set_value("Teste")
    by_label(app.button, "Aprovar Gate 2").click().run()
    assert not app.exception
    assert any("Aprove antes o Gate 1" in text for text in texts(app.error))
    assert not (demo / APPROVALS_FILE).exists()
