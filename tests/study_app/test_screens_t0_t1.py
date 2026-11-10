import json
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from sandbox_aero.study.protocol_freeze import (
    APPROVALS_FILE,
    approve,
    gate_section_hash,
    load_approvals,
    save_approvals,
)
from sandbox_aero.study.protocol_registry import (
    REGISTRY_FILE,
    create_study,
    load_registry,
    new_registry,
)
from sandbox_aero.study_app import study_screen

ROOT = Path(__file__).parents[2]
MAIN = ROOT / "src" / "sandbox_aero" / "study_app" / "main.py"
DEMO = ROOT / "examples" / "estudo-demonstracao.json"


@pytest.fixture
def demo(tmp_path):
    folder = tmp_path / "demo"
    create_study(load_registry(DEMO), folder)
    return folder


def app_at(screen, folder=None):
    app = AppTest.from_file(str(MAIN), default_timeout=30)
    app.session_state["screen"] = screen
    if folder is not None:
        app.session_state["study_dir"] = str(folder)
    return app.run()


def by_label(widgets, label):
    return next(widget for widget in widgets if widget.label == label)


def texts(elements):
    return [element.value for element in elements]


@pytest.fixture
def work(tmp_path, monkeypatch):
    """Work folder of the study screen inside ``tmp_path``, never in ``outputs/``."""
    folder = tmp_path / "estudos"
    monkeypatch.setattr(study_screen, "WORK_FOLDER", folder)
    return folder


def test_demo_copy_takes_a_free_folder_and_points_to_the_campaign_profile(work):
    taken = work / "estudo-demonstracao"
    create_study(new_registry(), taken)
    app = app_at("study")
    by_label(app.button, "Copiar o estudo de demonstração").click().run()
    assert not app.exception
    folder = work / "estudo-demonstracao-2"
    assert load_registry(taken / REGISTRY_FILE) == new_registry()  # nothing overwritten
    assert load_registry(folder / REGISTRY_FILE) == load_registry(DEMO)
    assert app.session_state["study_dir"] == str(folder)
    assert any("Estudo criado: estudo-demonstracao-2." in text for text in texts(app.success))
    state = app.table[0].value.set_index("Tela")
    assert state.loc["Perfil da campanha", "Situação"] == "pendente"
    assert state.loc["Contrato de evidência", "Situação"] == "concluída"
    assert any("Próximo passo: Perfil da campanha (Etapa 1" in text for text in texts(app.info))


def test_the_study_list_opens_a_study_that_a_reload_keeps_and_close_clears(work):
    for name in ("alfa", "beta"):
        create_study(new_registry(), work / name)
    app = app_at("study")
    by_label(app.button, "beta").click().run()
    assert app.session_state["study_dir"] == str(work / "beta")
    reloaded = AppTest.from_file(str(MAIN), default_timeout=30)
    reloaded.query_params.update(app.query_params)  # a page reload keeps only the address
    reloaded.session_state["screen"] = "study"
    reloaded.run()
    assert reloaded.session_state["study_dir"] == str(work / "beta")
    assert "Estudo aberto: beta" in texts(reloaded.subheader)
    by_label(reloaded.button, "Fechar estudo").click().run()
    assert not reloaded.exception
    assert "study_dir" not in reloaded.session_state
    assert "estudo" not in reloaded.query_params
    assert any("Estudo fechado: beta." in text for text in texts(reloaded.success))


def test_t0_creates_an_empty_study_and_refuses_an_existing_folder(tmp_path, work):
    folder = tmp_path / "novo"
    app = app_at("study")
    by_label(app.text_input, "Pasta nova").set_value(str(folder))
    by_label(app.button, "Criar estudo vazio").click().run()
    assert load_registry(folder / REGISTRY_FILE) == new_registry()
    by_label(app.text_input, "Pasta nova").set_value(str(folder))
    by_label(app.button, "Criar estudo vazio").click().run()
    assert not app.exception
    assert any("já existe" in text for text in texts(app.error))


def test_t0_open_of_a_registry_with_an_unknown_key_shows_the_key(tmp_path, work):
    registry = new_registry()
    registry["a1"]["chave_extra"] = 1
    (tmp_path / REGISTRY_FILE).write_text(json.dumps(registry), encoding="utf-8")
    app = app_at("study")
    by_label(app.text_input, "Pasta do estudo").set_value(str(tmp_path))
    by_label(app.button, "Abrir").click().run()
    assert not app.exception
    assert any("a1.chave_extra" in text for text in texts(app.error))
    assert "study_dir" not in app.session_state


def test_t1_of_an_open_study_with_invalid_json_shows_the_error(tmp_path):
    (tmp_path / REGISTRY_FILE).write_text("{", encoding="utf-8")
    app = app_at("profile", tmp_path)
    assert not app.exception
    assert any("Não foi possível ler o estudo" in text for text in texts(app.error))
    assert any("não pode ser lido" in text for text in texts(app.sidebar.error))


def test_t1_check_of_the_demonstration_example_has_no_pending(demo):
    app = app_at("profile", demo)
    assert len([field for field in app.caption if field.value.startswith("Classe:")]) == 9
    by_label(app.button, "Conferir Gate 1").click().run()
    assert not app.exception
    assert any("0 pendências" in text for text in texts(app.success))


def test_t1_cost_unit_cleared_and_saved_gives_pending_g1_08(demo):
    app = app_at("profile", demo)
    app.text_area(key="a1.budget.cost_unit").set_value("").run()
    by_label(app.button, "Salvar").click().run()
    assert not load_registry(demo / REGISTRY_FILE)["a1"]["budget"].get("cost_unit")
    by_label(app.button, "Conferir Gate 1").click().run()
    assert not app.exception
    assert any("**G1.08**" in text for text in texts(app.markdown))


def test_t1_approval_states_the_signed_section_and_needs_a_name(demo):
    app = app_at("profile", demo)
    digest = gate_section_hash(load_registry(demo / REGISTRY_FILE), 1)[:12]
    assert any("perfil suficiente" in text and digest in text for text in texts(app.markdown))
    by_label(app.button, "Aprovar Gate 1").click().run()  # one click, without a name
    assert any("Digite o nome de quem aprova" in text for text in texts(app.error))
    assert not (demo / APPROVALS_FILE).exists()
    by_label(app.text_input, "Nome de quem aprova").set_value("Teste")
    by_label(app.button, "Aprovar Gate 1").click().run()  # one click sends the typed name
    assert not app.exception
    assert load_approvals(demo / APPROVALS_FILE)["1"]["approver"] == "Teste"
    assert any("Gate 1: válida" in text for text in texts(app.success))
    assert all(button.label != "Aprovar Gate 1" for button in app.button)  # done, not armed
    assert "Perfil da campanha :material/check_circle:" in app.sidebar.radio[0].options


def test_t1_unchanged_save_keeps_the_approval_and_a_change_invalidates_it(demo):
    registry = load_registry(demo / REGISTRY_FILE)
    save_approvals(approve(registry, {}, 1, approver="Teste"), demo / APPROVALS_FILE)
    app = app_at("profile", demo)
    by_label(app.button, "Salvar").click().run()
    assert any("Gate 1: válida" in text for text in texts(app.success))
    app.text_area(key="a1.quality_target").set_value("Outra meta.").run()
    assert any("mudanças não salvas" in text for text in texts(app.warning))
    by_label(app.button, "Salvar").click().run()
    assert not app.exception
    assert any("Gate 1: inválida" in text for text in texts(app.warning))
    assert "Perfil da campanha :material/error:" in app.sidebar.radio[0].options
    assert not by_label(app.button, "Aprovar Gate 1").disabled  # the approval form is back
    app.text_area(key="a1.quality_target").set_value("Mais uma meta.").run()
    assert by_label(app.button, "Aprovar Gate 1").disabled  # unsaved changes: save first
