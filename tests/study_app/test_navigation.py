from pathlib import Path

from streamlit.testing.v1 import AppTest

from sandbox_aero.study.protocol_registry import create_study, load_registry

ROOT = Path(__file__).parents[2]
MAIN = ROOT / "src" / "sandbox_aero" / "study_app" / "main.py"
DEMO = ROOT / "examples" / "estudo-demonstracao.json"
SCREENS = {
    "study": "Estudo",
    "profile": "Perfil da campanha",
    "cards": "Fichas dos métodos",
    "contract": "Contrato de evidência",
    "reference": "Referência",
    "freeze": "Congelamento do contrato",
    "campaign": "Piloto e campanha principal",
    "results": "Resultados e declaração de adequação",
}


def test_app_opens_on_the_study_screen_with_the_app_name():
    app = AppTest.from_file(str(MAIN)).run()
    assert not app.exception
    assert not app.sidebar.title  # the logo carries the name; one h1 per page
    assert any(">HaltSim</p>" in html.value for html in app.sidebar.html)
    assert len(app.title) == 1 and app.main.title[0].value == "Estudo"


def test_each_screen_is_reachable_by_name_from_the_sidebar_in_the_order_of_the_stages():
    app = AppTest.from_file(str(MAIN)).run()
    assert tuple(app.sidebar.radio[0].options) == tuple(SCREENS.values())
    for key, name in SCREENS.items():
        app.sidebar.radio[0].set_value(key).run()
        assert not app.exception
        assert app.main.title[0].value == name


def test_the_forward_button_opens_the_next_screen():
    app = AppTest.from_file(str(MAIN)).run()
    next(button for button in app.button if button.label == "Seguir: Perfil da campanha").click()
    app.run()
    assert app.main.title[0].value == "Perfil da campanha"


def test_english_shows_the_screen_names_in_english():
    app = AppTest.from_file(str(MAIN))
    app.session_state["language"] = "en"
    app.run()
    assert not app.exception
    assert app.main.title[0].value == "Study"
    assert "Campaign profile" in app.sidebar.radio[0].options


def demo_app(tmp_path, screen):
    folder = tmp_path / "demo"
    create_study(load_registry(DEMO), folder)
    app = AppTest.from_file(str(MAIN), default_timeout=30)
    app.session_state["screen"] = screen
    app.session_state["study_dir"] = str(folder)
    return app.run()


def test_the_stepper_names_each_stage_with_its_state_in_words_and_marks_the_current(tmp_path):
    app = demo_app(tmp_path, "profile")
    (stepper,) = [html.value for html in app.main.html if 'class="stepper"' in html.value]
    assert '<nav aria-label="Progresso do estudo"><ol class="stepper">' in stepper
    assert stepper.count("<li ") == 5
    assert '<li class="stage pending current" aria-current="step">' in stepper
    assert '<span class="name">Caracterizar a campanha</span>' in stepper
    assert '<span class="status">pendente</span>' in stepper  # text, not color alone


def test_unsaved_edits_show_a_notice_in_the_sidebar_and_by_the_screen_buttons(tmp_path):
    app = demo_app(tmp_path, "profile")
    assert not app.sidebar.warning
    app.main.text_area[0].input("Outra decisão.").run()
    notice = "Esta tela tem mudanças não salvas. Salve antes de trocar de tela."
    assert any(text.value.startswith(notice) for text in app.sidebar.warning)
    assert any(text.value.startswith(notice) for text in app.main.warning)
