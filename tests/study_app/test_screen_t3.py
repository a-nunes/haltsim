from pathlib import Path

import pytest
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


@pytest.fixture
def demo(tmp_path):
    folder = tmp_path / "demo"
    create_study(load_registry(DEMO), folder)
    return folder


def t3(folder, substep):
    app = AppTest.from_file(str(MAIN), default_timeout=30)
    app.session_state["substep"] = substep
    app.session_state["study_dir"] = str(folder)
    return app.run()


def by_label(widgets, label):
    """The widget named ``label``; a required (*) or optional mark is left out."""
    return next(widget for widget in widgets if unmarked(widget.label) == label)


def unmarked(label):
    return label.removesuffix(" *").removesuffix(" (opcional)").removesuffix(" (optional)")


def saved(folder):
    return load_registry(folder / REGISTRY_FILE)["a3"]


def test_t3_shows_the_prior_expectations_as_a_grid_of_eligible_methods_by_condition(demo):
    app = t3(demo, "contract.items")
    assert not app.exception
    assert not app.main.warning  # an unchanged contract has no unsaved change
    cells = {area.label: area.value for area in app.text_area if " · " in area.label}
    expectations = saved(demo)["protocolo"]["prior_expectations"]
    assert cells == {
        f"{method} · nominal": expectations[method]["nominal"]
        for method in ("C03", "Naive", "AsaPy-inspired")  # Fixed is not eligible to A5
    }


def test_t3_campaign_count_below_the_minimum_gives_u14_with_the_minimum(demo):
    app = t3(demo, "contract.campaigns")
    by_label(app.number_input, "Número de campanhas").set_value(100)
    by_label(app.button, "Salvar e seguir").click().run()
    assert saved(demo)["execucao"]["campaigns"]["count"] == 100
    app.session_state["substep"] = "contract.precheck"
    app.run()
    assert not app.exception
    (pending,) = [m for m in app.markdown if m.value.startswith("- ")]
    assert "**3.5 Campanhas e sementes**" in [m.value for m in app.markdown]
    assert "100 campanhas" in pending.value and "195" in pending.value
    assert "U14" not in pending.value and "Item U14" in pending.proto.help  # code in (?)
    assert "falta a referência r" not in pending.value  # T4 runs the reference


def test_t3_u_view_has_28_items_with_their_sources_and_derived_values_wait_for_r(demo):
    app = t3(demo, "contract.precheck")
    derived, view = (table.value for table in app.table[-2:])
    assert view["Item"].tolist() == [f"U{number:02d}" for number in range(1, 29) if number != 12]
    assert all(view["Fonte"].str.len() > 0)
    assert "falta a referência r" in view.set_index("Item").loc["U01", "Pendências"]
    d = derived.set_index("Nome").loc["Semi-largura alvo d, condição nominal"]
    assert (d["Valor"], d["Regra"]) == ("a calcular depois da referência", "d = ε·r")


TECHNICAL = ("TypeError", "KeyError", "ValueError", "SamplingRange", "argument after")


def screen_texts(app):
    return [e.value for e in (*app.markdown, *app.error, *app.warning, *app.info, *app.caption)]


def test_t3_an_empty_study_names_what_is_missing_and_where_without_technical_text(tmp_path):
    folder = tmp_path / "novo"
    create_study(new_registry(), folder)
    app = t3(folder, "contract.precheck")
    assert not app.exception
    shown = screen_texts(app)
    assert not [text for text in shown if any(word in text for word in TECHNICAL)]
    assert any("Os valores derivados precisam da configuração" in text for text in shown)
    text = "\n".join(shown)
    assert "- Falta preencher: tipo de cenário, rótulo, faixa de altitude (ft)" in text
    assert "- Taxa de conclusão: falta preencher meta m e tolerância t." in text
    assert "- Preencha no passo 3.1." in text
    assert "- Inclua pelo menos uma condição." in text
    by_label(app.button, "Abrir o passo 3.1").click().run()
    assert app.session_state["substep"] == "contract.scenario"


def test_t3_the_scenario_asks_its_kind_first_and_shows_only_the_fields_of_that_kind(tmp_path):
    folder = tmp_path / "novo"
    create_study(new_registry(), folder)
    app = t3(folder, "contract.scenario")
    assert [unmarked(box.label) for box in app.selectbox] == ["Tipo de cenário"]
    kind = by_label(app.selectbox, "Tipo de cenário")
    assert kind.options == ["consumo de combustível", "engajamento ar-ar", "detecção radar"]
    kind.set_value("engagement").run()
    assert [unmarked(box.label) for box in app.selectbox] == [
        "Tipo de cenário",
        "Método de amostragem",
        "Saída do engajamento",
    ]
    assert not [n for n in app.number_input if "rota" in n.label or "vento" in n.label]
    kind.set_value("radar").run()
    assert "Saída do engajamento" not in [unmarked(box.label) for box in app.selectbox]
    assert any("RCS" in m.value for m in app.main.markdown)
    app.text_input(key="a3.0.scenario.radar.label").set_value("radar-teste")
    by_label(app.button, "Salvar e seguir").click().run()  # the ranges are still empty
    assert app.session_state["substep"] == "contract.scenario"
    (blocked,) = [e.value for e in app.main.error if e.value.startswith("O passo não foi")]
    assert "faixa de altitude (ft)" in blocked and "faixa da seção reta radar" in blocked
    by_label(app.button, "Salvar rascunho").click().run()
    scenario = saved(folder)["execucao"]["scenario"]
    assert scenario["kind"] == "radar" and scenario["label"] == "radar-teste"
    assert "route_distance_nm" not in scenario and "response" not in scenario


def test_t3_an_engagement_study_offers_only_the_nominal_condition(tmp_path):
    folder = tmp_path / "engajamento"
    registry = new_registry()
    registry["a3"]["execucao"]["scenario"]["kind"] = "engagement"
    create_study(registry, folder)
    app = t3(folder, "contract.conditions")
    by_label(app.button, "Incluir condição").click().run()
    assert by_label(app.selectbox, "Tipo de condição").options == ["nominal"]
    assert any("aceita só a condição nominal" in c.value for c in app.caption)


def test_t3_new_study_saves_a_heavy_tail_condition_with_the_keys_of_its_kind(tmp_path):
    folder = tmp_path / "novo"
    create_study(new_registry(), folder)
    app = t3(folder, "contract.conditions")
    by_label(app.button, "Incluir condição").click().run()
    by_label(app.text_input, "Nome da condição").set_value("heavy_tail")
    by_label(app.number_input, "Teto").set_value(800)
    by_label(app.selectbox, "Tipo de condição").set_value("day_factor").run()
    by_label(app.selectbox, "Tipo de condição").set_value("heavy_tail").run()
    by_label(app.number_input, "Probabilidade do evento").set_value(0.05)
    by_label(app.button, "Salvar rascunho").click().run()
    assert not app.exception
    (condition,) = saved(folder)["execucao"]["conditions"]
    assert condition["name"] == "heavy_tail" and condition["n_max"] == 800
    assert condition["model"] == {
        "kind": "heavy_tail",
        "event_probability": 0.05,
        "event_wind_mean_kt": None,
        "event_wind_standard_deviation_kt": None,
    }
    assert condition["reference"] is None
