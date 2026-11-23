"""The start screen (Início) and its guided path: open, create and copy a study."""

import json
import os
from pathlib import Path

from streamlit.testing.v1 import AppTest

from sandbox_aero.study.protocol_registry import (
    REGISTRY_FILE,
    create_study,
    load_registry,
    new_registry,
)

ROOT = Path(__file__).parents[2]
MAIN = ROOT / "src" / "sandbox_aero" / "study_app" / "main.py"
DEMO = ROOT / "examples" / "estudo-demonstracao.json"


def fresh(**query):
    """A new session, as a new browser tab; ``query`` is the page address."""
    app = AppTest.from_file(str(MAIN), default_timeout=30)
    app.query_params.update(query)
    return app.run()


def app_at(substep, folder):
    app = AppTest.from_file(str(MAIN), default_timeout=30)
    app.session_state["substep"] = substep
    app.session_state["study_dir"] = str(folder)
    return app.run()


def click(app, key):
    next(button for button in app.button if button.key == key).click().run()
    assert not app.exception
    return app


def button(app, key):
    return next(button for button in app.button if button.key == key)


def texts(elements):
    return [element.value for element in elements]


def html(app):
    return "".join(texts(app.main.html))


def test_the_entry_screen_without_studies_has_no_resume_card_and_no_sidebar(work):
    app = fresh()
    assert not app.exception
    assert texts(app.main.title) == ["HaltSim"]
    assert "start.resume" not in [b.key for b in app.button]
    assert not app.sidebar.button  # no stage tree before a study is open
    assert app.main.button_group[0].key == "language"  # the language stays on the screen
    assert [b.label for b in app.main.button if b.key.startswith("start.")] == [
        "Abrir outro estudo",
        "Começar um estudo novo",
        "Copiar um exemplo",
        "Ajuda: metodologia",
    ]
    assert html(app).count('<span class="number">') == 5  # the five stages


def test_the_resume_card_points_to_the_last_opened_study_and_sub_step(work):
    for name, seconds in (("alfa", 1_000), ("beta", 2_000)):
        create_study(load_registry(DEMO), work / name)
        os.utime(work / name / REGISTRY_FILE, (seconds, seconds))
    # Without a record, the card shows the study changed last, at its first open sub-step.
    app = fresh()
    assert "**beta**" in texts(app.main.markdown)
    assert "Etapa 1 · Caracterizar a campanha · Passo 5 de 5" in texts(app.main.caption)
    app_at("cards.parameters", work / "alfa")  # the app records the study and the sub-step
    app = fresh()
    assert "**alfa**" in texts(app.main.markdown)
    assert "Etapa 2 · Classificar os métodos · Passo 3 de 5" in texts(app.main.caption)
    assert "0 de 5 etapas concluídas" in html(app)  # Gate 1 of the demonstration is open
    click(app, "start.resume")
    assert app.session_state["study_dir"] == str(work / "alfa")
    assert app.session_state["substep"] == "cards.parameters"


def test_a_damaged_recent_record_is_left_out_quietly(work):
    create_study(new_registry(), work / "alfa")
    (work / "ultimo-estudo.json").write_text("{", encoding="utf-8")
    app = fresh()
    assert not app.exception and not app.error
    assert "**alfa**" in texts(app.main.markdown)


def test_open_another_shows_the_work_folder_as_a_tree_and_opens_the_chosen_study(work):
    create_study(new_registry(), work / "alfa")
    create_study(load_registry(DEMO), work / "beta")
    (work / "velho").mkdir()
    (work / "velho" / REGISTRY_FILE).write_text('{"a9": 1}', encoding="utf-8")
    app = click(fresh(), "start.choose.open")
    assert texts(app.main.title) == ["Escolher um estudo"]
    tree = html(app)
    assert f"<strong>{work}</strong>" in tree  # the root row: the work folder
    assert "Etapa 1 · passo 1 de 5" in tree.split("alfa")[1]
    assert "Etapa 1 · passo 5 de 5" in tree.split("beta")[1]
    assert "Este estudo não pode ser lido." in tree.split("velho")[1]
    assert button(app, "open.choose.velho").disabled
    assert button(app, "path.next").disabled  # nothing chosen yet
    click(app, "open.choose.beta")
    assert button(app, "open.choose.beta").label == "Escolhido"
    click(app, "path.next")
    assert texts(app.main.title) == ["Confirmar"]
    assert "O estudo abre no passo 1.5 Gate 1 · perfil suficiente." in texts(app.main.markdown)
    click(app, "path.next")  # "Abrir estudo"
    assert app.session_state["study_dir"] == str(work / "beta")
    assert app.session_state["substep"] == "profile.gate"
    assert any("Estudo aberto: beta." in text for text in texts(app.success))
    assert button(app, "nav-home").label == "Início"  # the sidebar tree is back
    # A page reload keeps the open study and the sub-step.
    reloaded = fresh(**app.query_params)
    assert reloaded.session_state["study_dir"] == str(work / "beta")
    assert reloaded.session_state["substep"] == "profile.gate"


def test_open_a_folder_outside_the_work_folder_says_why_it_cannot_be_read(tmp_path, work):
    registry = new_registry()
    registry["a1"]["chave_extra"] = 1
    (tmp_path / "fora").mkdir()
    (tmp_path / "fora" / REGISTRY_FILE).write_text(json.dumps(registry), encoding="utf-8")
    app = click(fresh(), "start.choose.open")
    assert "A pasta de trabalho ainda não tem estudos." in texts(app.main.caption)[0]
    app.text_input(key="start.open.outside").set_value(str(tmp_path / "fora"))
    click(app, "open.outside")
    (error,) = texts(app.error)
    assert "não pode ser lido" in error and "estudo.json" in error
    assert "chave_extra" not in error and "unknown key" not in error  # no technical text
    assert "study_dir" not in app.session_state
    create_study(new_registry(), tmp_path / "outro")
    app.text_input(key="start.open.outside").set_value(str(tmp_path / "outro"))
    click(app, "open.outside")
    assert texts(app.main.title) == ["Confirmar"]


def test_a_new_study_refuses_a_taken_or_unsafe_name_then_is_created_and_opened(work):
    create_study(load_registry(DEMO), work / "novo-estudo")
    app = click(fresh(), "start.choose.new")
    assert app.text_input(key="start.new.name").value == "novo-estudo-2"  # a free name
    click(app, "path.back")
    assert texts(app.main.title) == ["HaltSim"]  # "Voltar" from step 2 is the entry screen
    click(app, "start.choose.new")
    for name, reason in (("novo-estudo", "já existe"), ("com espaço", "não podem ser usados")):
        app.text_input(key="start.new.name").set_value(name)
        click(app, "path.next")
        assert texts(app.main.title) == ["Dar um nome ao estudo"]
        assert reason in texts(app.error)[0]
    app.text_input(key="start.new.name").set_value("meu-estudo")
    click(app, "path.next")
    assert texts(app.main.title) == ["Confirmar"]
    click(app, "path.next")  # "Criar estudo"
    assert load_registry(work / "meu-estudo" / REGISTRY_FILE) == new_registry()
    assert load_registry(work / "novo-estudo" / REGISTRY_FILE) == load_registry(DEMO)
    assert app.session_state["study_dir"] == str(work / "meu-estudo")
    assert app.session_state["substep"] == "profile.decision"


def test_copy_an_example_takes_a_free_folder_and_opens_its_first_open_sub_step(work):
    create_study(new_registry(), work / "estudo-demonstracao")
    app = click(fresh(), "start.choose.copy")
    assert button(app, "copy.choose.estudo-demonstracao").label == "Escolhido"
    click(app, "copy.choose.estudo-cenario-01")
    assert app.text_input(key="start.copy.name.estudo-cenario-01").value == "estudo-cenario-01"
    click(app, "copy.choose.estudo-demonstracao")
    name = app.text_input(key="start.copy.name.estudo-demonstracao")
    assert name.value == "estudo-demonstracao-2"
    click(app, "path.next")
    assert texts(app.main.title) == ["Confirmar"]
    click(app, "path.next")  # "Copiar exemplo"
    folder = work / "estudo-demonstracao-2"
    assert load_registry(folder / REGISTRY_FILE) == load_registry(DEMO)
    assert load_registry(work / "estudo-demonstracao" / REGISTRY_FILE) == new_registry()
    assert app.session_state["study_dir"] == str(folder)
    assert app.session_state["substep"] == "profile.gate"  # Gate 1 waits for its approval
    assert any("Estudo criado: estudo-demonstracao-2." in text for text in texts(app.success))


def test_the_logo_and_the_start_item_open_the_entry_screen_and_close_ends_the_study(work):
    create_study(load_registry(DEMO), work / "alfa")
    app = app_at("cards.parameters", work / "alfa")
    click(app, "nav-home")
    assert texts(app.main.title) == ["HaltSim"]
    assert "**alfa**" in texts(app.main.markdown)  # the card shows the open study
    click(app, "start.choose.open")  # into the guided path ...
    click(app, "hs-home")  # ... and the logo leaves it
    assert texts(app.main.title) == ["HaltSim"]
    click(app, "start.close")
    assert "study_dir" not in app.session_state
    assert "estudo" not in app.query_params
    assert any("Estudo fechado: alfa." in text for text in texts(app.success))
    assert not app.sidebar.button


def test_the_language_stays_when_a_study_opens_from_the_entry_screen(work):
    create_study(new_registry(), work / "alfa")
    app = fresh()
    app.main.button_group[0].set_value("en").run()
    assert texts(app.main.title) == ["HaltSim"] and "Get started" in texts(app.main.header)
    click(app, "start.resume")
    assert app.session_state["study_dir"] == str(work / "alfa")
    assert app.session_state["language"] == "en"
    assert texts(app.main.title) == ["Supported decision, estimand and sampling unit"]


def test_an_open_study_that_cannot_be_read_shows_why_and_can_be_closed(work):
    (work / "quebrado").mkdir(parents=True)
    (work / "quebrado" / REGISTRY_FILE).write_text("{", encoding="utf-8")
    app = app_at("home", work / "quebrado")
    assert not app.exception
    assert any("não pode ser lido" in text for text in texts(app.main.error))
    assert "start.resume" not in [b.key for b in app.button]
    click(app, "start.close")
    assert "study_dir" not in app.session_state
