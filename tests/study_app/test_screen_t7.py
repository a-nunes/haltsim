import json
import re
from pathlib import Path

import pytest
from streamlit.runtime.memory_media_file_storage import MemoryMediaFileStorage
from streamlit.testing.v1 import AppTest

from sandbox_aero.cli import main
from sandbox_aero.study.adequacy import ADEQUATE
from sandbox_aero.study.protocol_freeze import FROZEN_CONFIG, freeze_manifest
from sandbox_aero.study.protocol_registry import (
    REGISTRY_FILE,
    create_study,
    export_a3_config,
    load_registry,
)
from sandbox_aero.study.protocol_report import A4_FILE, A5_FILE, EXPECTATIONS_FILE, METHODOLOGY_FILE
from sandbox_aero.study.run_outputs import artifact_hashes, write_new_json

ROOT = Path(__file__).parents[2]
MAIN = ROOT / "src" / "sandbox_aero" / "study_app" / "main.py"
DEMO = ROOT / "examples" / "estudo-demonstracao.json"
T7, EVALUATE = "results.declaration", "results.evaluate"
CANDIDATES = ("C03", "Naive", "AsaPy-inspired")  # the eligible cards of the demonstration
GENERATE = "Gerar registro (A4) e declaração (A5)"


def demo_registry():
    """Demonstration study with a test ``r`` and 4 campaigns, so the run takes about 1 s."""
    registry = load_registry(DEMO)
    execution = registry["a3"]["execucao"]
    execution["conditions"][0]["reference"] = {
        "value": 1100.0,
        "source": "test value",
        "summary_sha256": None,
    }
    execution["campaigns"]["count"] = 4
    return registry


def freeze_folder(folder, registry, config):
    """Stands for ``freeze``, which needs a clean Git tree: same files and manifest."""
    folder.mkdir(parents=True)
    write_new_json(folder / FROZEN_CONFIG, config)
    approvals = {str(gate): {"gate": gate} for gate in (1, 2, 3)}
    manifest = freeze_manifest(
        registry,
        approvals,
        version=folder.name,
        created_at="2026-10-25",
        provenance={"revision": "test"},
        file_hashes=artifact_hashes(folder, [FROZEN_CONFIG]),
        repository_hashes={},
    )
    write_new_json(folder / "manifest.json", manifest)


@pytest.fixture(scope="module")
def campaign(tmp_path_factory):
    """One main campaign of the test registry, run by the CLI; the tests only read it."""
    registry = demo_registry()
    root = tmp_path_factory.mktemp("rodada")
    config = write_new_json(root / FROZEN_CONFIG, export_a3_config(registry))
    run = root / "campanha-1"
    assert main(["study-campaign", "--config", str(config), "--output-dir", str(run)]) == 0
    return registry, run


@pytest.fixture
def study(tmp_path, campaign):
    """Study folder with the frozen A3 v1 and one completed evaluation of the campaign."""
    registry, run = campaign
    folder = tmp_path / "demo"
    create_study(registry, folder)
    freeze_folder(folder / "congelado" / "v1", registry, export_a3_config(registry))
    evaluation = folder / "avaliacoes" / "avaliacao-1"
    assert main(["study-evaluate", "--run-dir", str(run), "--output-dir", str(evaluation)]) == 0
    return folder


def app_at(folder, substep=T7):
    app = AppTest.from_file(str(MAIN), default_timeout=30)
    app.session_state["substep"] = substep
    app.session_state["study_dir"] = str(folder)
    return app.run()


def by_label(widgets, label):
    """The widget named ``label``; a required (*) or optional mark is left out."""
    return next(widget for widget in widgets if unmarked(widget.label) == label)


def unmarked(label):
    return label.removesuffix(" *").removesuffix(" (opcional)").removesuffix(" (optional)")


def texts(elements):
    return [element.value for element in elements]


def generated(folder):
    app = app_at(folder)
    by_label(app.button, GENERATE).click().run()
    assert not app.exception
    return app


def test_results_without_a_frozen_contract_shows_the_notice_and_no_action_button(tmp_path):
    folder = tmp_path / "demo"
    create_study(load_registry(DEMO), folder)
    app = app_at(folder, EVALUATE)
    assert not app.exception
    assert any("Não há contrato congelado" in text for text in texts(app.warning))
    assert not [button for button in app.main.button if not button.key.startswith("nav.")]
    app = app_at(folder)
    assert any("Avalie a campanha principal no passo 5.1" in text for text in texts(app.info))


def test_t7_generates_the_four_files_in_a_new_folder_and_shows_the_a5_summary(study):
    app = generated(study)
    report = study / "relatorios" / "avaliacao-1"
    assert sorted(p.name for p in report.iterdir()) == sorted(
        [A4_FILE, A5_FILE, EXPECTATIONS_FILE, METHODOLOGY_FILE]
    )
    assert any(
        "declaração de adequação (A5) gerados em relatorios/avaliacao-1" in text
        for text in texts(app.success)
    )
    assert any("Seleção condicional:" in text for text in texts(app.success) + texts(app.warning))
    table = next(text for text in texts(app.markdown) if text.startswith("| Candidato |"))
    for label in CANDIDATES:
        assert f"| {label} | " in table or f"| **{label}** | " in table
    assert any(text.startswith("**Ressalvas:**") for text in texts(app.markdown))
    assert [tab.label for tab in app.tabs] == [
        "Registro de resultados (A4)",
        "Declaração de adequação (A5)",
        "Expectativas × resultado (U26)",
        "Avaliação da metodologia",
    ]
    assert not any(button.label == GENERATE for button in app.button)


def test_t7_a_run_config_other_than_the_frozen_a3_blocks_the_a5_with_the_core_message(study):
    registry = load_registry(study / REGISTRY_FILE)
    config = export_a3_config(registry)
    config["campaigns"]["count"] = 5
    freeze_folder(study / "congelado" / "v2", registry, config)  # the newest is the default
    app = generated(study)
    (refusal,) = [text for text in texts(app.error) if "não foram gerados" in text]
    assert "difere do contrato congelado" in refusal and "campaigns.count" in refusal
    assert "bloqueia o A5" in refusal
    assert not (study / "relatorios").exists()


def test_t7_the_a5_download_holds_the_content_of_the_generated_file(study, monkeypatch):
    stored = {}
    original = MemoryMediaFileStorage.load_and_get_id

    def keep(self, data, *args, **kwargs):
        file_id = original(self, data, *args, **kwargs)
        stored[file_id] = data
        return file_id

    monkeypatch.setattr(MemoryMediaFileStorage, "load_and_get_id", keep)
    app = generated(study)
    url = by_label(app.download_button, f"Declaração de adequação (A5) — {A5_FILE}").proto.url
    content = stored[Path(url).stem]
    assert content.decode("utf-8") == (study / "relatorios" / "avaliacao-1" / A5_FILE).read_text(
        encoding="utf-8"
    )


def with_demo_verdict(evaluation):
    """The verdict of the full demonstration study (200 campaigns): C03 and Naive adequate,
    C03 selected. The 4 test campaigns are too few for it, so the test writes it."""
    path = evaluation / "summary.json"
    summary = json.loads(path.read_text(encoding="utf-8"))
    (condition,) = summary["conditions"]
    for method in condition["methods"]:
        if method["label"] in ("C03", "Naive"):
            method["a5"] = {**method["a5"], "state": ADEQUATE, "limitations": []}
            method["requirements"] = {
                name: {**entry, "outcome": "meets"}
                for name, entry in method["requirements"].items()
            }
    winner = next(m["name"] for m in condition["methods"] if m["label"] == "C03")
    condition["selection"]["winners"] = [winner]
    path.write_text(json.dumps(summary), encoding="utf-8")


def test_t7_the_verdict_comes_first_with_the_adequate_candidates_and_word_chips(study):
    """The A5 verdict opens the screen: the selection and the adequate candidates, then one
    chip per requirement and A5 state, each with its word, and the files by name."""
    generated(study)
    with_demo_verdict(study / "avaliacoes" / "avaliacao-1")
    app = app_at(study)
    assert not app.exception
    assert texts(app.success)[0] == (
        "Seleção condicional: C03. Candidatos adequados nesta condição: C03 e Naive."
    )
    table = next(text for text in texts(app.markdown) if text.startswith("| Candidato |"))
    assert "| **C03** | :green-badge[:material/check: atende] |" in table
    assert table.count(":green-badge[:material/check_circle: adequado]") == 2
    assert "adequado] · **selecionado** |" in table
    words = {word for word in re.findall(r"-badge\[:material/\w+: ([^\]]+)\]", table)}
    assert words <= {"atende", "atende com tolerância", "falha", "inconclusivo"} | {
        "adequado",
        "inadequado",
        "evidência insuficiente",
        "incompatível",
    }
    assert [b.label for b in app.download_button] == [
        f"Registro de resultados (A4) — {A4_FILE}",
        f"Declaração de adequação (A5) — {A5_FILE}",
        f"Expectativas × resultado (U26) — {EXPECTATIONS_FILE}",
        f"Avaliação da metodologia — {METHODOLOGY_FILE}",
    ]
