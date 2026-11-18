from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from sandbox_aero.study.protocol_freeze import (
    APPROVALS_FILE,
    INVALID,
    VALID,
    approval_status,
    approve,
    gate_section_hash,
    load_approvals,
    save_approvals,
)
from sandbox_aero.study.protocol_registry import (
    REGISTRY_FILE,
    create_study,
    load_registry,
)

ROOT = Path(__file__).parents[2]
MAIN = ROOT / "src" / "sandbox_aero" / "study_app" / "main.py"
DEMO = ROOT / "examples" / "estudo-demonstracao.json"


@pytest.fixture
def demo(tmp_path):
    folder = tmp_path / "demo"
    create_study(load_registry(DEMO), folder)
    return folder


def app_at(substep, folder=None):
    app = AppTest.from_file(str(MAIN), default_timeout=30)
    app.session_state["substep"] = substep
    if folder is not None:
        app.session_state["study_dir"] = str(folder)
    return app.run()


def by_label(widgets, label):
    """The widget named ``label``; a required (*) or optional mark is left out."""
    return next(widget for widget in widgets if unmarked(widget.label) == label)


def unmarked(label):
    return label.removesuffix(" *").removesuffix(" (opcional)").removesuffix(" (optional)")


def texts(elements):
    return [element.value for element in elements]


def test_t1_of_an_open_study_with_invalid_json_shows_the_error(tmp_path):
    (tmp_path / REGISTRY_FILE).write_text("{", encoding="utf-8")
    app = app_at("profile.decision", tmp_path)
    assert not app.exception
    assert any("está danificado" in text for text in texts(app.error))
    assert not any("Expecting" in text for text in texts(app.error))  # no JSON error text
    assert any("não pode ser lido" in text for text in texts(app.sidebar.error))


def test_t1_gate_1_of_the_demonstration_example_has_no_pending(demo):
    app = app_at("profile.gate", demo)
    assert not app.exception
    assert any("O Gate 1 tem 0 pendências" in text for text in texts(app.success))


def test_t1_cost_unit_cleared_and_saved_gives_pending_g1_08_under_its_sub_step(demo):
    app = app_at("profile.budget", demo)
    app.text_input(key="a1.budget.cost_unit").set_value("").run()
    by_label(app.button, "Salvar e seguir").click().run()
    # A required part is empty: nothing is saved, and the field says what it misses.
    assert app.session_state["substep"] == "profile.budget"
    assert load_registry(demo / REGISTRY_FILE)["a1"]["budget"]["cost_unit"]
    missing = "Falta preencher Unidade de custo em Orçamento."
    assert sum(missing in text for text in texts(app.main.error)) == 2  # field and footer
    by_label(app.button, "Salvar rascunho").click().run()  # a draft saves anyway
    assert not load_registry(demo / REGISTRY_FILE)["a1"]["budget"].get("cost_unit")
    assert not app.exception
    app.session_state["substep"] = "profile.gate"
    app.run()
    pending = "- Orçamento: falta preencher a unidade de custo."
    assert pending in texts(app.markdown)  # the field by name, without the item code
    assert "Item G1.08" in next(m for m in app.markdown if m.value == pending).proto.help
    assert "**1.4 Orçamento, teto e limites de domínio**" in texts(app.markdown)
    by_label(app.button, "Abrir o passo 1.4").click().run()
    assert app.session_state["substep"] == "profile.budget"


def test_t1_approval_states_the_signed_section_and_needs_the_confirmation_and_a_name(demo):
    app = app_at("profile.gate", demo)
    digest = gate_section_hash(load_registry(demo / REGISTRY_FILE), 1)[:12]
    assert any("perfil da campanha (A1)" in text and digest in text for text in texts(app.caption))
    by_label(app.button, "Aprovar Gate 1").click().run()  # one click, unconfirmed
    assert any("Marque a confirmação" in text for text in texts(app.error))
    by_label(app.checkbox, "Confirmo a aprovação do Gate 1 · perfil suficiente").check()
    by_label(app.button, "Aprovar Gate 1").click().run()  # confirmed, without a name
    assert any("Digite o nome de quem aprova" in text for text in texts(app.error))
    assert not (demo / APPROVALS_FILE).exists()
    by_label(app.checkbox, "Confirmo a aprovação do Gate 1 · perfil suficiente").check()
    by_label(app.text_input, "Nome de quem aprova").set_value("Teste")
    by_label(app.button, "Aprovar Gate 1").click().run()  # one click sends the typed name
    assert not app.exception
    assert load_approvals(demo / APPROVALS_FILE)["1"]["approver"] == "Teste"
    assert any("Gate 1: válida" in text for text in texts(app.success))
    assert all(button.label != "Aprovar Gate 1" for button in app.button)  # done, not armed
    stepper = next(html.value for html in app.main.html if 'class="stepper"' in html.value)
    assert '<li class="stage done current reached"' in stepper


def test_t1_unchanged_save_keeps_the_approval_and_a_change_invalidates_it(demo):
    registry = load_registry(demo / REGISTRY_FILE)
    save_approvals(approve(registry, {}, 1, approver="Teste"), demo / APPROVALS_FILE)

    def gate1():
        study = (load_registry(demo / REGISTRY_FILE), load_approvals(demo / APPROVALS_FILE))
        return approval_status(*study)[1]

    app = app_at("profile.quality", demo)
    by_label(app.button, "Salvar e seguir").click().run()
    assert gate1() == VALID
    app = app_at("profile.quality", demo)
    app.text_area(key="a1.quality_target").set_value("Outra meta.").run()
    assert any("mudanças não salvas" in text for text in texts(app.warning))
    by_label(app.button, "Salvar e seguir").click().run()
    assert not app.exception
    assert gate1() == INVALID
    app = app_at("profile.gate", demo)
    assert any("Gate 1: inválida" in text for text in texts(app.warning))
    assert not by_label(app.button, "Aprovar Gate 1").disabled  # the approval form is back
    stepper = next(html.value for html in app.main.html if 'class="stepper"' in html.value)
    assert '<li class="stage attention current reached"' in stepper
    assert '<span class="status">precisa de revisão</span>' in stepper
