from pathlib import Path

from streamlit.testing.v1 import AppTest

MAIN = Path(__file__).parents[2] / "src" / "sandbox_aero" / "study_app" / "main.py"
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
    assert app.sidebar.title[0].value == "HaltSim"
    assert app.main.title[0].value == "Estudo"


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
