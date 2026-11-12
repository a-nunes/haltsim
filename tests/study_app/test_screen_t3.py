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
    return next(widget for widget in widgets if widget.label == label)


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
    (pendings,) = [m.value for m in app.markdown if m.value.startswith("- **")]
    assert "**3.5 Campanhas e sementes**" in [m.value for m in app.markdown]
    assert "**U14**" in pendings and "100 campanhas" in pendings and "195" in pendings
    assert "falta a referência r" not in pendings  # T4 runs the reference


def test_t3_u_view_has_28_items_with_their_sources_and_derived_values_wait_for_r(demo):
    app = t3(demo, "contract.precheck")
    derived, view = (table.value for table in app.table[-2:])
    assert view["Item"].tolist() == [f"U{number:02d}" for number in range(1, 29) if number != 12]
    assert all(view["Fonte"].str.len() > 0)
    assert "falta a referência r" in view.set_index("Item").loc["U01", "Pendências"]
    d = derived.set_index("Nome").loc["Semi-largura alvo d, condição nominal"]
    assert (d["Valor"], d["Regra"]) == ("a calcular depois da referência", "d = ε·r")


def test_t3_new_study_saves_a_heavy_tail_condition_with_the_keys_of_its_kind(tmp_path):
    folder = tmp_path / "novo"
    create_study(new_registry(), folder)
    app = t3(folder, "contract.precheck")
    assert not app.exception
    assert any("configuração de execução válida" in error.value for error in app.error)
    app = t3(folder, "contract.conditions")
    by_label(app.button, "Incluir condição").click().run()
    by_label(app.text_input, "Nome da condição").set_value("heavy_tail")
    by_label(app.number_input, "Teto").set_value(800)
    by_label(app.selectbox, "Tipo de condição").set_value("day_factor").run()
    by_label(app.selectbox, "Tipo de condição").set_value("heavy_tail").run()
    by_label(app.number_input, "Probabilidade do evento").set_value(0.05)
    by_label(app.button, "Salvar e seguir").click().run()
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
