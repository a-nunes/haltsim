from pathlib import Path

from streamlit.testing.v1 import AppTest

MAIN = Path(__file__).parents[2] / "src" / "sandbox_aero" / "study_app" / "main.py"
SCREEN_TITLES = (
    "T0 Estudo",
    "T1 Perfil",
    "T2 Cartões",
    "T3 Contrato",
    "T4 Referência e Gate 3",
    "T5 Congelamento",
    "T6 Execução",
    "T7 Resultados",
)


def test_app_opens_on_the_study_screen_with_the_app_title():
    app = AppTest.from_file(str(MAIN)).run()
    assert not app.exception
    assert app.sidebar.title[0].value == "HaltSim — assistente da metodologia"
    assert app.main.title[0].value == "T0 Estudo"


def test_each_of_the_eight_screens_is_reachable_from_the_sidebar():
    app = AppTest.from_file(str(MAIN)).run()
    assert tuple(app.sidebar.radio[0].options) == SCREEN_TITLES
    for title in SCREEN_TITLES:
        app.sidebar.radio[0].set_value(title).run()
        assert not app.exception
        assert app.main.title[0].value == title
