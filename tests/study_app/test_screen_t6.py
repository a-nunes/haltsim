import hashlib
import json
import sys
import time
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from sandbox_aero.study.protocol_registry import (
    REGISTRY_FILE,
    a3_hash,
    create_study,
    export_a3_config,
    load_registry,
)
from sandbox_aero.study.protocol_runs import resume_command
from sandbox_aero.study_app import jobs
from sandbox_aero.study_app.jobs import job_status, start_job

ROOT = Path(__file__).parents[2]
MAIN = ROOT / "src" / "sandbox_aero" / "study_app" / "main.py"
DEMO = ROOT / "examples" / "estudo-demonstracao.json"
T6, PILOT = "campaign.main", "campaign.pilot"
CONFIRM = "Confirmo a campanha principal sobre o contrato congelado"


@pytest.fixture
def demo(tmp_path):
    folder = tmp_path / "demo"
    create_study(load_registry(DEMO), folder)
    return folder


@pytest.fixture
def started(monkeypatch):
    """Record the arguments given to the process adapter; run a short command instead."""
    calls = []

    def start(args, *, jobs_dir, name):
        calls.append(list(args))
        stand_in = [sys.executable, "-c", "print('processo simulado')"]
        return start_job(stand_in, jobs_dir=jobs_dir, name=name)

    monkeypatch.setattr(jobs, "start_job", start)
    return calls


def freeze_demo(folder):
    """A frozen folder of the registry, with the files that the T6 reads from a freeze."""
    registry = load_registry(folder / REGISTRY_FILE)
    frozen = folder / "congelado" / "v1"
    frozen.mkdir(parents=True)
    config = frozen / "a3-config.json"
    config.write_text(json.dumps(export_a3_config(registry)))
    manifest = {
        "version": "demonstracao-v1",
        "a3_sha256": a3_hash(registry),
        "files": {config.name: hashlib.sha256(config.read_bytes()).hexdigest()},
    }
    (frozen / "manifest.json").write_text(json.dumps(manifest))
    return config


def write_manifest(run_dir, *, status, completed):
    """The part of a ``study-campaign`` manifest that the run state reads."""
    run_dir.mkdir(parents=True)
    manifest = {
        "status": status,
        "campaign_count": 200,
        "selection": {"methods": ["c01", "fixed_budget"]},
        "conditions": {"nominal": {"completed_campaigns": completed, "elapsed_seconds": 12.5}},
        "error": None,
    }
    (run_dir / "manifest.json").write_text(json.dumps(manifest))


def app_at(folder, substep=T6):
    app = AppTest.from_file(str(MAIN), default_timeout=30)
    app.session_state["substep"] = substep
    app.session_state["study_dir"] = str(folder)
    return app.run()


def by_label(widgets, label):
    return next(widget for widget in widgets if widget.label == label)


def texts(elements):
    return [element.value for element in elements]


def value(args, flag):
    return args[args.index(flag) + 1]


def wait(jobs_dir, name, timeout=30.0):
    deadline = time.monotonic() + timeout
    while (status := job_status(jobs_dir, name)).running:
        assert time.monotonic() < deadline, status.log_tail
        time.sleep(0.05)
    return status


def test_t6_without_a_frozen_a3_shows_the_notice_and_no_run_button(demo):
    app = app_at(demo)
    assert not app.exception
    assert any("Não há contrato congelado" in text for text in texts(app.warning))
    assert not [button for button in app.main.button if not button.key.startswith("nav.")]


def test_t6_main_campaign_runs_study_campaign_on_the_frozen_config(demo, started):
    config = freeze_demo(demo)
    app = app_at(demo)
    assert any(a3_hash(load_registry(demo / REGISTRY_FILE)) in text for text in texts(app.markdown))
    assert by_label(app.button, "Rodar campanha principal").disabled
    by_label(app.checkbox, CONFIRM).check().run()
    by_label(app.button, "Rodar campanha principal").click().run()
    assert not app.exception
    args = started[-1]
    assert "study-campaign" in args
    assert value(args, "--config") == str(config)
    assert value(args, "--output-dir") == str(demo / "rodadas" / "campanha-1")
    assert any("Campanha principal campanha-1 iniciada" in text for text in texts(app.success))


def test_t6_a_second_main_campaign_needs_the_confirmation(demo, started):
    freeze_demo(demo)
    write_manifest(demo / "rodadas" / "campanha-1", status="completed", completed=200)
    app = app_at(demo)
    summary = "200 campanhas por condição × 4 método(s) × 1 condição(ões)"
    assert any(summary in text and "demonstracao-v1" in text for text in texts(app.caption))
    assert any("campanha principal concluída: campanha-1" in text for text in texts(app.caption))
    assert by_label(app.button, "Rodar campanha principal").disabled
    by_label(app.text_input, "Nome da rodada da campanha principal").set_value("campanha-2")
    by_label(app.checkbox, "Rodar outra campanha principal").check().run()
    by_label(app.button, "Rodar campanha principal").click().run()
    assert not app.exception
    assert value(started[-1], "--output-dir") == str(demo / "rodadas" / "campanha-2")


def test_t6_pilot_records_its_seed_purpose_and_then_blocks_the_main_campaign(demo, started):
    freeze_demo(demo)
    used = load_registry(demo / REGISTRY_FILE)["a3"]["protocolo"]["used_seed_purposes"]
    app = app_at(demo, PILOT)
    assert any("U08" in text and "U27" in text for text in texts(app.caption))
    assert by_label(app.button, "Rodar rodada piloto").disabled
    app.checkbox[0].check().run()
    by_label(app.button, "Rodar rodada piloto").click().run()
    assert not app.exception
    args = started[-1]
    assert value(args, "--output-dir") == str(demo / "rodadas" / "piloto-exploratorio-1")
    pilot = json.loads(Path(value(args, "--config")).read_text())
    assert pilot["campaigns"]["count"] == 3
    registry = load_registry(demo / REGISTRY_FILE)
    assert registry["a3"]["protocolo"]["used_seed_purposes"] == [
        *used,
        pilot["campaigns"]["purpose"],
    ]
    app = app_at(demo)
    assert any("campanha principal está bloqueada" in text for text in texts(app.error))
    assert all(button.label != "Rodar campanha principal" for button in app.button)


def test_t6_a_failed_process_shows_failed_with_the_exit_code_and_the_log(demo):
    freeze_demo(demo)
    code = (
        "import sys\nprint('linha 1', flush=True)\nprint('erro técnico', file=sys.stderr)\n"
        "sys.exit(1)"
    )
    start_job([sys.executable, "-c", code], jobs_dir=demo / "logs", name="rodada-campanha-1")
    assert wait(demo / "logs", "rodada-campanha-1").exit_code == 1
    app = app_at(demo)
    assert not app.exception
    assert "Estado: falhou. Código de saída: 1." in texts(app.error)
    assert app.code[0].value == "linha 1\nerro técnico"
    assert "Pasta: rodadas/campanha-1" in texts(app.caption)  # relative to the study
    assert by_label(app.text_input, "Nome da rodada da campanha principal").value == "campanha-2"


def test_t6_a_failed_run_with_its_manifest_can_be_resumed(demo, started):
    freeze_demo(demo)
    code = "import sys; sys.exit(1)"
    start_job([sys.executable, "-c", code], jobs_dir=demo / "logs", name="rodada-campanha-1")
    wait(demo / "logs", "rodada-campanha-1")
    write_manifest(demo / "rodadas" / "campanha-1", status="failed", completed=40)
    app = app_at(demo)
    by_label(app.button, "Retomar campanha-1").click().run()
    assert not app.exception
    assert started == [resume_command(demo / "rodadas" / "campanha-1")]


def test_t6_a_running_run_keeps_its_state_after_a_reload_and_resumes_once_interrupted(
    demo, tmp_path, started
):
    freeze_demo(demo)
    gate, run = tmp_path / "go", demo / "rodadas" / "campanha-1"
    code = (
        "import pathlib, sys, time\nwhile not pathlib.Path(sys.argv[1]).exists(): time.sleep(.05)"
    )
    start_job(
        [sys.executable, "-c", code, str(gate)], jobs_dir=demo / "logs", name="rodada-campanha-1"
    )
    write_manifest(run, status="running", completed=40)
    try:
        for _ in range(2):  # a new AppTest is a reloaded page: the state comes from the files
            app = app_at(demo)
            assert not app.exception
            assert "Estado: rodando." in texts(app.info)
            assert any("concluídos: 80 (" in text for text in texts(app.markdown))
    finally:
        gate.touch()
    wait(demo / "logs", "rodada-campanha-1")
    app = app_at(demo)  # the process ended, but the manifest still says "running"
    assert "Estado: interrompida. Código de saída: 0." in texts(app.warning)
    by_label(app.button, "Retomar campanha-1").click().run()
    assert not app.exception
    assert started == [resume_command(run)]
    assert job_status(demo / "logs", "retomada-campanha-1-1")


def test_results_screen_evaluates_a_completed_main_campaign_with_the_frozen_campaign_count(
    demo, started
):
    freeze_demo(demo)
    for name in ("campanha-1", "piloto-exploratorio-1"):
        start_job([sys.executable, "-c", "pass"], jobs_dir=demo / "logs", name="rodada-" + name)
        wait(demo / "logs", "rodada-" + name)
        write_manifest(demo / "rodadas" / name, status="completed", completed=200)
    app = app_at(demo, "results.evaluate")
    selector = by_label(app.selectbox, "Campanha principal a avaliar")
    assert selector.options == ["campanha-1"]  # the pilot data stay out of the evaluation
    by_label(app.button, "Rodar avaliação").click().run()
    assert not app.exception
    args = started[-1]
    assert "study-evaluate" in args
    assert value(args, "--run-dir") == str(demo / "rodadas" / "campanha-1")
    assert value(args, "--output-dir") == str(demo / "avaliacoes" / "avaliacao-1")
    assert value(args, "--campaigns") == "200"
    assert "**Avaliação: avaliacao-1**" in texts(app.markdown)


def test_t6_a_running_campaign_turns_off_the_run_button_even_when_confirmed(demo, tmp_path):
    freeze_demo(demo)
    gate = tmp_path / "go"
    code = (
        "import pathlib, sys, time\nwhile not pathlib.Path(sys.argv[1]).exists(): time.sleep(.05)"
    )
    start_job(
        [sys.executable, "-c", code, str(gate)], jobs_dir=demo / "logs", name="rodada-campanha-1"
    )
    write_manifest(demo / "rodadas" / "campanha-1", status="running", completed=40)
    try:
        app = app_at(demo)
        by_label(app.checkbox, CONFIRM).check().run()
        assert not app.exception
        assert by_label(app.button, "Rodar campanha principal").disabled
        assert any("Espere o fim de campanha-1" in text for text in texts(app.caption))
    finally:
        gate.touch()
    wait(demo / "logs", "rodada-campanha-1")
