from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from sandbox_aero.study.protocol_freeze import (
    APPROVALS_FILE,
    approve,
    load_approvals,
    save_approvals,
)
from sandbox_aero.study.protocol_registry import REGISTRY_FILE, create_study, load_registry
from sandbox_aero.study.protocol_runs import StudyFolders
from sandbox_aero.study_app import substeps
from sandbox_aero.study_app.substep_states import substep_states
from sandbox_aero.study_app.substeps import Stage, SubStep

ROOT = Path(__file__).parents[2]
MAIN = ROOT / "src" / "sandbox_aero" / "study_app" / "main.py"
DEMO = ROOT / "examples" / "estudo-demonstracao.json"


@pytest.fixture
def demo(tmp_path):
    folder = tmp_path / "demo"
    create_study(load_registry(DEMO), folder)
    return folder


def app_at(substep, folder=None, language=None):
    app = AppTest.from_file(str(MAIN), default_timeout=30)
    app.session_state["substep"] = substep
    if folder is not None:
        app.session_state["study_dir"] = str(folder)
    if language is not None:
        app.session_state["language"] = language
    return app.run()


def by_key(widgets, key):
    return next(widget for widget in widgets if widget.key == key)


def field_names(app):
    """Bold field names of the form card: one per schema field on screen."""
    names = [m for m in app.main.markdown if m.proto.help and m.value[:2] == "**"]
    return [m.value.split("**")[1] for m in names]


def stepper(app):
    (html,) = [html.value for html in app.main.html if 'class="stepper"' in html.value]
    return html


def test_app_opens_on_the_start_item_with_the_app_name():
    app = AppTest.from_file(str(MAIN)).run()
    assert not app.exception
    assert app.session_state["substep"] == "home"
    assert any(button.label == "HaltSim" for button in app.main.button)  # the logo
    assert len(app.title) == 1 and app.main.title[0].value == "HaltSim"


def test_without_an_open_study_a_sub_step_address_opens_the_start_screen():
    app = AppTest.from_file(str(MAIN))
    app.query_params["passo"] = "cards.parameters"
    app.run()
    assert not app.exception
    assert app.session_state["substep"] == "home"
    assert app.query_params["passo"] == "home"


def test_the_haltsim_logo_goes_back_to_the_start_screen(demo):
    app = app_at("cards.parameters", demo)
    next(button for button in app.sidebar.button if button.key == "hs-home").click().run()
    assert not app.exception
    assert app.main.title[0].value == "HaltSim"


def test_the_tree_opens_the_stage_of_the_open_sub_step_and_closes_the_others(demo):
    app = app_at("cards.parameters", demo)
    assert not app.exception
    labels = [button.label for button in app.sidebar.button if button.key != "hs-home"]
    assert labels[:2] == ["Início", "1. Caracterizar a campanha"]
    assert labels[2:7] == [
        "2.1 Fichas dos métodos",
        "2.2 Identificação, papel e objetivo",
        "2.3 Parâmetros, compatibilidade e elegibilidade",
        "2.4 Família, pressupostos, garantia e riscos",
        "2.5 Conjunto de comparação e Gate 2",
    ]
    assert labels[7:] == [
        "3. Preparar o contrato",
        "4. Executar a avaliação",
        "5. Registrar os resultados e declarar a adequação",
        "Ajuda: metodologia",  # the methodology text, apart from the stages
    ]
    assert by_key(app.sidebar.button, "nav-cards-parameters").help == "Passo aberto"
    assert app.main.caption[0].value == "Etapa 2 · Passo 3 de 5"
    assert app.main.title[0].value == "Parâmetros, compatibilidade e elegibilidade"


def test_a_closed_stage_opens_its_first_sub_step_that_is_not_done(demo):
    app = app_at("home", demo)
    by_key(app.sidebar.button, "nav-stage-1").click().run()
    assert not app.exception
    # The demonstration profile is filled in; only Gate 1 waits for its approval.
    assert app.session_state["substep"] == "profile.gate"
    assert app.main.title[0].value == "Gate 1 · perfil suficiente"
    assert app.query_params["passo"] == "profile.gate"  # a reload keeps the sub-step


def test_back_and_forward_walk_the_sub_steps_in_order(demo):
    app = app_at("profile.decision", demo)
    assert app.main.title[0].value == "Decisão apoiada, estimando e unidade amostral"
    by_key(app.main.button, "nav.save_next").click().run()  # nothing changed; it moves on
    assert app.session_state["substep"] == "profile.condition"
    by_key(app.main.button, "nav.back").click().run()
    assert not app.exception
    assert app.session_state["substep"] == "profile.decision"
    by_key(app.main.button, "nav.back").click().run()  # the first sub-step goes to Início
    assert app.session_state["substep"] == "home"


def test_english_shows_the_sub_step_names_in_english(demo):
    app = app_at("profile.gate", demo, language="en")
    assert not app.exception
    assert app.main.caption[0].value == "Stage 1 · Step 5 of 5"
    assert app.main.title[0].value == "Gate 1 · sufficient profile"
    assert "1.4 Budget, cap and domain limits" in [b.label for b in app.sidebar.button]


def test_a_sub_step_shows_only_its_fields(demo):
    app = app_at("profile.quality", demo)
    assert not app.exception
    assert field_names(app) == ["Meta de qualidade", "Consequências da parada"]
    assert [area.label for area in app.main.text_area] == [
        "Meta de qualidade",
        "Justificativa *",  # A1.05 is a decision; A1.06 is free text
        "Consequências da parada",
    ]


def test_save_and_continue_saves_only_the_fields_of_the_sub_step_and_opens_the_next(demo):
    before = load_registry(demo / REGISTRY_FILE)["a1"]
    app = app_at("profile.quality", demo)
    app.text_area(key="a1.quality_target").set_value("Outra meta.").run()
    by_key(app.main.button, "nav.save_next").click().run()
    assert not app.exception
    after = load_registry(demo / REGISTRY_FILE)["a1"]
    assert after["quality_target"] == "Outra meta."
    assert {k: v for k, v in after.items() if k != "quality_target"} == {
        k: v for k, v in before.items() if k != "quality_target"
    }
    assert app.session_state["substep"] == "profile.budget"
    assert any("Perfil da campanha (A1) salvo" in s.value for s in app.success)


def test_a_regrouped_map_changes_the_navigation_and_the_fields_with_no_screen_edit(
    demo, monkeypatch
):
    """The map in substeps.py is the single source of the sub-steps."""
    regrouped = (
        Stage(
            1,
            (
                SubStep("profile.all_but_budget", "screen.profile", "profile", ("A1.05", "A1.01")),
                SubStep("profile.budget_only", "substep.profile.budget", "profile", ("A1.07",)),
            ),
        ),
        *substeps.STAGES[1:],
    )
    monkeypatch.setattr(substeps, "STAGES", regrouped)
    app = app_at("profile.all_but_budget", demo)
    assert not app.exception
    labels = [button.label for button in app.sidebar.button if button.key != "hs-home"]
    assert labels[1:3] == ["1.1 Perfil da campanha", "1.2 Orçamento, teto e limites de domínio"]
    assert app.main.caption[0].value == "Etapa 1 · Passo 1 de 2"
    assert field_names(app) == ["Meta de qualidade", "Decisão apoiada"]  # the order of the map
    by_key(app.main.button, "nav.save_next").click().run()
    assert app.session_state["substep"] == "profile.budget_only"
    assert field_names(app) == ["Orçamento"]


def test_sub_step_states_come_from_the_pendings_of_the_checks(demo):
    registry = load_registry(demo / REGISTRY_FILE)
    registry["a1"]["budget"]["cost_unit"] = None  # G1.08, cleared in field A1.07
    states = substep_states(registry, {}, StudyFolders(demo))
    assert states["profile.budget"] == "pending"
    assert {states[key] for key in ("profile.decision", "profile.condition")} == {"done"}
    assert states["profile.gate"] == "pending"  # no approval yet
    # The contract waits only for r, but stage 1 is open: the cascade shows it waiting.
    assert states["contract.precheck"] == "waiting"
    assert states["reference.r"] == "pending"


def test_the_stepper_shows_a_done_stage_as_a_closed_check_with_its_state_in_words(demo):
    registry = load_registry(demo / REGISTRY_FILE)
    approvals = approve(registry, approve(registry, {}, 1, approver="Teste"), 2, approver="Teste")
    save_approvals(approvals, demo / APPROVALS_FILE)
    app = app_at("contract.scenario", demo)
    html = stepper(app)
    assert '<nav aria-label="Progresso do estudo"><ol class="stepper">' in html
    assert html.count("<li ") == 5
    # Stages 1 to 3 are done; stage 3 (the contract) is the open stage.
    assert '<li class="stage done current reached" aria-current="step">' in html
    app = app_at("profile.decision", demo)
    html = stepper(app)
    done = html.split("<li ")[3]  # stage 3, seen from stage 1
    assert done.startswith('class="stage done"')
    assert '<span class="check" aria-hidden="true"></span>' in done
    assert '<span class="status">concluída</span>' in done  # text, not color alone
    assert '<span class="status">pendente</span>' in html


def test_a_done_stage_after_an_open_stage_waits_for_it_everywhere(demo):
    """Gate 1 of the demonstration waits for its approval: stage 3 is done but waits."""
    app = app_at("profile.decision", demo)
    assert not app.exception
    stage_3 = stepper(app).split("<li ")[3]
    assert stage_3.startswith('class="stage waiting"')
    assert '<span class="status">aguarda a etapa 1</span>' in stage_3
    assert "aguarda a etapa 1" in [c.value for c in app.sidebar.caption]
    approvals = load_approvals(demo / APPROVALS_FILE)
    assert approvals == {}  # the cascade changes no approval


def test_unsaved_edits_show_a_notice_in_the_sidebar_and_by_the_footer_buttons(demo):
    app = app_at("profile.decision", demo)
    assert not app.sidebar.warning
    app.main.text_area[0].input("Outra decisão.").run()
    notice = "Este passo tem mudanças não salvas."
    assert any(text.value.startswith(notice) for text in app.sidebar.warning)
    assert any(text.value.startswith(notice) for text in app.main.warning)
