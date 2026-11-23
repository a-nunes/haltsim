import json
import sys
import time
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from sandbox_aero.study import protocol_freeze
from sandbox_aero.study.protocol_freeze import (
    APPROVALS_FILE,
    approve,
    load_approvals,
    save_approvals,
)
from sandbox_aero.study.protocol_registry import (
    REGISTRY_FILE,
    a3_hash,
    create_study,
    load_registry,
    save_registry,
)
from sandbox_aero.study.protocol_runs import fill_reference_from_summary
from sandbox_aero.study.reference import summarize_reference
from sandbox_aero.study_app.jobs import job_status, start_job
from sandbox_aero.study_app.reference_screen import JOB_PREFIX

ROOT = Path(__file__).parents[2]
MAIN = ROOT / "src" / "sandbox_aero" / "study_app" / "main.py"
DEMO = ROOT / "examples" / "estudo-demonstracao.json"
T4, GATE3, T5 = "reference.r", "reference.gate", "freeze"


@pytest.fixture
def demo(tmp_path):
    folder = tmp_path / "demo"
    create_study(load_registry(DEMO), folder)
    return folder


def app_at(substep, folder):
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


def write_final_stage(reference_dir):
    """A final stage of the nominal condition, in the format of ``study-reference``."""
    stage = reference_dir / "nominal" / "final"
    stage.mkdir(parents=True)
    summary = summarize_reference(
        [1110.0, 1118.0] * 500, confidence_level=0.99, relative_target=0.002
    )
    (stage / "summary.json").write_text(json.dumps(summary), encoding="utf-8")
    (stage / "manifest.json").write_text(json.dumps({"status": "completed"}), encoding="utf-8")
    return stage / "summary.json"


def wait(jobs_dir, name, timeout=60.0):
    deadline = time.monotonic() + timeout
    while (status := job_status(jobs_dir, name)).running:
        assert time.monotonic() < deadline, status.log_tail
        time.sleep(0.1)
    return status


def test_t4_shows_the_nominal_condition_without_r_and_the_run_button(demo):
    app = app_at(T4, demo)
    assert not app.exception
    conditions = app.table[0].value.set_index("Condição")
    assert conditions.loc["nominal", "r"] == "sem r"
    assert by_label(app.button, "Rodar referência")


def test_t4_use_r_fills_the_registry_and_gate_3_has_no_pending(demo):
    summary = write_final_stage(demo / "referencia" / "ref-1")
    start_job(
        [sys.executable, "-c", "print('nominal: met')"],
        jobs_dir=demo / "logs",
        name=JOB_PREFIX + "ref-1",
    )
    assert wait(demo / "logs", JOB_PREFIX + "ref-1").exit_code == 0
    app = app_at(T4, demo)
    assert any("terminou sem erro" in text for text in texts(app.success))
    assert "nominal: met" in app.code[0].value
    by_label(app.button, "Usar este r").click().run()
    assert not app.exception
    reference = load_registry(demo / REGISTRY_FILE)["a3"]["execucao"]["conditions"][0]["reference"]
    assert reference["value"] == pytest.approx(1114.0)
    assert not Path(reference["source"]).is_absolute()
    assert (ROOT / reference["source"]).resolve() == summary.resolve()
    assert app.table[0].value.set_index("Condição").loc["nominal", "r"] == "1.114"  # pt-BR
    assert all(button.label != "Usar este r" for button in app.button)  # r is in use
    assert all(button.label != "Rodar referência" for button in app.button)
    app = app_at(GATE3, demo)
    assert any("O Gate 3 tem 0 pendências" in text for text in texts(app.success))


def test_t4_approval_of_gate_3_without_gate_2_shows_the_core_refusal(demo):
    registry = load_registry(demo / REGISTRY_FILE)
    save_approvals(approve(registry, {}, 1, approver="Teste"), demo / APPROVALS_FILE)
    app = app_at(GATE3, demo)
    by_label(app.checkbox, "Confirmo a aprovação do Gate 3 · contrato congelável").check()
    by_label(app.text_input, "Nome de quem aprova").set_value("Teste")
    by_label(app.button, "Aprovar Gate 3").click().run()
    assert not app.exception
    assert any("Aprove antes o Gate 2" in text for text in texts(app.error))
    assert "3" not in load_approvals(demo / APPROVALS_FILE)


def test_t5_freezes_after_the_confirmation_and_then_disables_the_frozen_version(
    demo, tmp_path, monkeypatch
):
    def clean_tree():
        return {"revision": "0123abc", "status_porcelain": "", "source_sha256": {}}

    monkeypatch.setattr(protocol_freeze, "code_provenance", clean_tree)
    registry = fill_reference_from_summary(
        load_registry(demo / REGISTRY_FILE), "nominal", write_final_stage(tmp_path / "ref")
    )
    save_registry(registry, demo / REGISTRY_FILE)
    approvals = {}
    for gate in (1, 2, 3):
        approvals = approve(registry, approvals, gate, approver="Teste")
    save_approvals(approvals, demo / APPROVALS_FILE)

    app = app_at(T5, demo)
    assert app.table[0].value["Aprovação"].tolist() == ["válida"] * 3
    assert by_label(app.button, "Congelar").disabled
    by_label(app.text_input, "Pasta nova, dentro de congelado/").set_value("v1")
    confirm = "Confirmo o congelamento do contrato de evidência na versão demonstracao-v1."
    by_label(app.checkbox, confirm).check().run()
    by_label(app.button, "Congelar").click().run()
    assert not app.exception
    frozen = demo / "congelado" / "v1"
    assert {p.name for p in frozen.iterdir()} == {
        "a3-config.json",
        "a1.md",
        "a2.md",
        "a3.md",
        "manifest.json",
    }
    assert json.loads((frozen / "manifest.json").read_text())["version"] == "demonstracao-v1"
    assert any(a3_hash(registry) in text for text in texts(app.markdown))
    assert any("git tag -a a3-demonstracao-v1 0123abc" in code.value for code in app.code)
    manifest = json.loads((frozen / "manifest.json").read_text())
    hashes = app.table[1].value.set_index("Arquivo")["SHA-256 (início)"]
    assert hashes["a1.md"] == manifest["files"]["a1.md"][:12]  # short in the table
    assert any(f"{manifest['files']['a1.md']}  a1.md" in code.value for code in app.code)
    assert [button.label for button in app.download_button] == [
        "Perfil da campanha (A1) — a1.md",
        "Fichas dos métodos (A2) — a2.md",
        "Contrato de evidência (A3) — a3.md",
    ]

    assert any("demonstracao-v1 já está congelada" in text for text in texts(app.success))
    assert by_label(app.button, "Congelar").disabled  # the frozen version is done
    assert all(field.label != "Pasta nova, dentro de congelado/" for field in app.text_input)


def test_t4_runs_the_demo_reference_and_shows_its_stages_after_a_reload(demo):
    """Runs the real ``study-reference`` of the demonstration (about 6 s)."""
    app = app_at(T4, demo)
    by_label(app.button, "Rodar referência").click().run()
    assert any("Referência ref-1 iniciada" in text for text in texts(app.success))
    assert wait(demo / "logs", JOB_PREFIX + "ref-1").exit_code == 0
    app = app_at(T4, demo)  # a new session: the state comes from the files
    assert not app.exception
    stages = app.table[1].value.set_index("Estágio")
    assert stages.loc["final", "Meta de precisão"] == "atingida"
    assert stages.loc["final", "Semi-largura relativa"].endswith(" %")  # as in the log
    by_label(app.button, "Usar este r").click().run()
    reference = load_registry(demo / REGISTRY_FILE)["a3"]["execucao"]["conditions"][0]["reference"]
    assert reference["source"].endswith("referencia/ref-1/nominal/final/summary.json")


def test_t4_a_running_reference_turns_off_the_run_button_until_it_ends(demo, tmp_path):
    gate = tmp_path / "go"
    code = (
        "import pathlib, sys, time\nwhile not pathlib.Path(sys.argv[1]).exists(): time.sleep(.05)"
    )
    start_job(
        [sys.executable, "-c", code, str(gate)], jobs_dir=demo / "logs", name=JOB_PREFIX + "ref-1"
    )
    try:
        app = app_at(T4, demo)
        assert not app.exception
        assert by_label(app.button, "Rodar referência").disabled  # no second run by a click
        assert any("Espere o fim de ref-1" in text for text in texts(app.caption))
    finally:
        gate.touch()
    deadline = time.monotonic() + 30
    while job_status(demo / "logs", JOB_PREFIX + "ref-1").running:
        assert time.monotonic() < deadline
        time.sleep(0.05)
    assert not by_label(app_at(T4, demo).button, "Rodar referência").disabled
