import hashlib
import json
import time
from pathlib import Path

import pytest

from sandbox_aero.study import protocol_runs
from sandbox_aero.study.protocol_registry import a3_hash, export_a3_config, load_registry
from sandbox_aero.study.protocol_runs import (
    CLI,
    StudyFolders,
    campaign_command,
    evaluate_command,
    evaluation_summary,
    fill_reference_from_summary,
    final_reference,
    frozen_a3,
    pilot_command,
    reference_command,
    reference_in_use,
    reference_stages,
    refuse_changed_registry,
    resume_command,
    run_state,
)
from sandbox_aero.study_app.jobs import job_status, start_job

EXAMPLES = Path(__file__).parents[2] / "examples"
DEMO = EXAMPLES / "estudo-demonstracao.json"


def _value(args, flag):
    return args[args.index(flag) + 1]


def _write_stage(reference_dir, stage, *, met, mean=1000.0):
    directory = reference_dir / "nominal" / stage
    directory.mkdir(parents=True)
    summary = {
        "sample_count": 10,
        "mean": mean,
        "relative_half_width": 0.001,
        "precision_target_met": met,
    }
    (directory / "summary.json").write_text(json.dumps(summary))
    (directory / "manifest.json").write_text("{}")
    return directory / "summary.json"


def _wait(jobs_dir, name, timeout=180.0):
    deadline = time.monotonic() + timeout
    while (status := job_status(jobs_dir, name)).running:
        assert time.monotonic() < deadline, status.log_tail
        time.sleep(0.2)
    assert status.exit_code == 0, status.log_tail
    return status


def test_evaluate_arguments_carry_the_run_the_output_and_the_campaign_count(tmp_path):
    folders = StudyFolders(tmp_path)
    args = evaluate_command(folders.run("campanha"), folders.evaluation("avaliacao"), campaigns=200)
    assert args[: len(CLI) + 1] == [*CLI, "study-evaluate"]
    assert _value(args, "--run-dir") == str(tmp_path / "rodadas" / "campanha")
    assert _value(args, "--output-dir") == str(tmp_path / "avaliacoes" / "avaliacao")
    assert _value(args, "--campaigns") == "200"
    assert resume_command(folders.run("campanha"))[len(CLI) :] == [
        "study-resume",
        "--run-dir",
        str(tmp_path / "rodadas" / "campanha"),
    ]


def test_pilot_data_stay_out_of_the_evaluation_and_only_a_completed_run_is_not_resumable(
    tmp_path,
):
    folders = StudyFolders(tmp_path)
    with pytest.raises(ValueError, match="rodada piloto não entram na avaliação"):
        evaluate_command(folders.pilot("1"), folders.evaluation("avaliacao"), campaigns=3)
    for run, status, evaluable, resumable in [
        (folders.run("campanha"), "completed", True, False),
        (folders.pilot("1"), "completed", False, False),
        (folders.run("falhou"), "failed", False, True),
        (folders.run("parou"), "running", False, True),
    ]:
        run.mkdir(parents=True)
        manifest = {
            "status": status,
            "campaign_count": 3,
            "selection": {"methods": ["c03"]},
            "conditions": {"nominal": {"completed_campaigns": 1, "elapsed_seconds": 1.0}},
            "error": None,
        }
        (run / "manifest.json").write_text(json.dumps(manifest))
        state = run_state(run)
        assert (state.evaluable, state.resumable) == (evaluable, resumable), run.name


def test_folders_come_from_the_study_folder_and_not_from_the_current_directory(
    tmp_path, monkeypatch
):
    root = tmp_path / "estudo"
    folders = StudyFolders(root)

    def convention():
        return [
            folders.reference("r1"),
            folders.run("c1"),
            folders.pilot("p1"),
            folders.evaluation("a1"),
            folders.logs,
        ]

    before = convention()
    (tmp_path / "outro").mkdir()
    monkeypatch.chdir(tmp_path / "outro")
    assert (
        convention()
        == before
        == [
            root / "referencia" / "r1",
            root / "rodadas" / "c1",
            root / "rodadas" / "piloto-exploratorio-p1",
            root / "avaliacoes" / "a1",
            root / "logs",
        ]
    )
    with pytest.raises(ValueError, match="absoluto"):
        StudyFolders(Path("estudo"))
    for name in ("", "..", "a/b"):
        with pytest.raises(ValueError, match="sem barra"):
            folders.run(name)


def test_reference_command_writes_the_exported_config_and_names_the_conditions_without_r(tmp_path):
    registry = load_registry(DEMO)
    output = StudyFolders(tmp_path).reference("ref-1")
    args = reference_command(registry, output)
    config = Path(_value(args, "--config"))
    assert json.loads(config.read_text()) == export_a3_config(registry)
    assert config.parent == output.parent and not output.exists()
    assert _value(args, "--output-dir") == str(output)
    assert args[args.index("--conditions") + 1 :] == ["nominal"]
    with pytest.raises(FileExistsError):
        reference_command(registry, output)
    with pytest.raises(ValueError, match="já têm r"):
        reference_command(load_registry(EXAMPLES / "estudo-cenario-01.json"), tmp_path / "r2")


def test_fill_reference_from_summary_records_value_source_and_sha256(tmp_path, monkeypatch):
    monkeypatch.setattr(protocol_runs, "REPOSITORY", tmp_path)
    registry = load_registry(DEMO)
    summary = _write_stage(tmp_path, "final", met=True, mean=1114.7)
    filled = fill_reference_from_summary(registry, "nominal", summary)
    assert filled["a3"]["execucao"]["conditions"][0]["reference"] == {
        "value": 1114.7,
        "source": "nominal/final/summary.json",  # relative to the repository root
        "summary_sha256": hashlib.sha256(summary.read_bytes()).hexdigest(),
    }
    assert registry["a3"]["execucao"]["conditions"][0]["reference"] is None
    with pytest.raises(ValueError, match="Condição desconhecida"):
        fill_reference_from_summary(registry, "outra", summary)
    missed = _write_stage(tmp_path, "preliminary", met=False)
    with pytest.raises(ValueError, match="meta"):
        fill_reference_from_summary(registry, "nominal", missed)
    assert not reference_in_use(registry, "nominal", summary)
    assert reference_in_use(filled, "nominal", summary)
    assert not reference_in_use(filled, "nominal", missed)  # another stage of the run


def test_r_comes_from_the_last_stage_after_the_preliminary_that_met_the_target(tmp_path):
    _write_stage(tmp_path, "preliminary", met=True)
    with pytest.raises(ValueError, match="ainda não atingiu"):
        final_reference(tmp_path, "nominal")
    _write_stage(tmp_path, "final", met=False)
    _write_stage(tmp_path, "extension-01", met=True, mean=1001.0)
    (tmp_path / "nominal" / "extension-02").mkdir()  # no manifest yet: not a stage
    stages = reference_stages(tmp_path, "nominal")
    assert [stage.name for stage in stages] == ["preliminary", "final", "extension-01"]
    assert final_reference(tmp_path, "nominal") == stages[-1]
    assert stages[-1].mean == 1001.0


def test_pilot_uses_a_new_seed_purpose_and_adds_it_to_the_used_purposes(tmp_path):
    registry = load_registry(DEMO)
    frozen = tmp_path / "a3-config.json"
    frozen.write_text(json.dumps(export_a3_config(registry)))
    folders = StudyFolders(tmp_path / "estudo")
    args, updated = pilot_command(registry, frozen, folders.pilot("p1"), campaign_count=3)
    pilot = json.loads(Path(_value(args, "--config")).read_text())
    main = json.loads(frozen.read_text())
    used = registry["a3"]["protocolo"]["used_seed_purposes"]
    purpose = pilot["campaigns"]["purpose"]
    planned = {main["campaigns"]["purpose"], *main["reference_plan"].values()}
    assert purpose not in {*used, *planned}
    assert pilot == {**main, "campaigns": {"purpose": purpose, "count": 3}}
    assert updated["a3"]["protocolo"]["used_seed_purposes"] == [*used, purpose]
    assert registry["a3"]["protocolo"]["used_seed_purposes"] == used
    assert args[len(CLI)] == "study-campaign"
    assert _value(args, "--output-dir") == str(folders.pilot("p1"))
    assert run_state(folders.pilot("p1")) is None  # the command has not run yet
    with pytest.raises(ValueError, match="piloto-exploratorio-"):
        pilot_command(registry, frozen, folders.run("p2"), campaign_count=3)
    with pytest.raises(ValueError, match="rodada piloto"):
        campaign_command(frozen, folders.pilot("p1"))
    with pytest.raises(ValueError, match="campaign_count"):
        pilot_command(registry, frozen, folders.pilot("p3"), campaign_count=0)


def test_frozen_a3_refuses_a_changed_config_and_the_main_campaign_a_changed_registry(tmp_path):
    registry = load_registry(DEMO)
    folder = tmp_path / "congelado" / "v1"
    folder.mkdir(parents=True)
    config = folder / "a3-config.json"
    config.write_text(json.dumps(export_a3_config(registry)))
    digest = hashlib.sha256(config.read_bytes()).hexdigest()
    manifest = {"version": "v1", "a3_sha256": a3_hash(registry), "files": {config.name: digest}}
    frozen = frozen_a3(folder, manifest)
    assert (frozen.config, frozen.version, frozen.campaign_count) == (config, "v1", 200)
    refuse_changed_registry(registry, frozen)
    _, after_pilot = pilot_command(
        registry, config, StudyFolders(tmp_path).pilot("p1"), campaign_count=2
    )
    with pytest.raises(ValueError, match="U27"):
        refuse_changed_registry(after_pilot, frozen)
    config.write_text(config.read_text().replace('"count": 200', '"count": 201'))
    with pytest.raises(ValueError, match="SHA-256 do manifesto"):
        frozen_a3(folder, manifest)


@pytest.mark.slow
def test_demo_study_runs_reference_campaign_pilot_and_evaluation_through_the_adapter(tmp_path):
    """Integration: about 30 s on the author's machine; marked slow, run with `-m slow`."""
    folders = StudyFolders(tmp_path / "estudo")
    registry = load_registry(DEMO)
    reference = folders.reference("ref-1")
    start_job(reference_command(registry, reference), jobs_dir=folders.logs, name="ref-1")
    _wait(folders.logs, "ref-1")
    stage = final_reference(reference, "nominal")
    assert stage.name == "final" and stage.precision_target_met
    registry = fill_reference_from_summary(registry, "nominal", stage.summary_path)
    # Stands for congelado/<versao>/a3-config.json: the freeze needs a clean Git tree.
    frozen = tmp_path / "a3-config.json"
    frozen.write_text(json.dumps(export_a3_config(registry)))

    run, pilot = folders.run("campanha-1"), folders.pilot("p1")
    pilot_args, registry = pilot_command(registry, frozen, pilot, campaign_count=2)
    start_job(campaign_command(frozen, run), jobs_dir=folders.logs, name="campanha-1")
    start_job(pilot_args, jobs_dir=folders.logs, name="piloto-1")
    _wait(folders.logs, "campanha-1")
    _wait(folders.logs, "piloto-1")
    state, pilot_state = run_state(run), run_state(pilot)
    assert (state.status, state.exploratory, state.campaign_count) == ("completed", False, 200)
    assert state.completed_campaigns == {"nominal": 200}
    assert state.completed_pairs == 200 * len(state.methods) and state.error is None
    assert (pilot_state.status, pilot_state.exploratory) == ("completed", True)
    assert pilot_state.completed_campaigns == {"nominal": 2}

    evaluation = folders.evaluation("avaliacao-1")
    start_job(evaluate_command(run, evaluation, campaigns=200), jobs_dir=folders.logs, name="av-1")
    _wait(folders.logs, "av-1")
    summary = evaluation_summary(evaluation)
    assert [condition["condition"] for condition in summary["conditions"]] == ["nominal"]
