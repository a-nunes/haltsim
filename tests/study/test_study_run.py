import json
from pathlib import Path

import pytest

from sandbox_aero.reporting.campaign_results import load_campaign_result_files
from sandbox_aero.study.adequacy import INCOMPATIBLE
from sandbox_aero.study.campaign_run import (
    load_condition_records,
    load_run_config,
    resume_study_run,
    start_study_run,
)
from sandbox_aero.study.evaluation import evaluate_study
from sandbox_aero.study.run_outputs import sha256_file

CONFIG = Path(__file__).parents[1] / "fixtures" / "study-config-reduced.json"


@pytest.fixture(scope="module")
def run_dir(tmp_path_factory):
    directory = tmp_path_factory.mktemp("study") / "run"
    start_study_run(
        config_path=CONFIG, output_dir=directory, conditions=None, methods=None, command="test"
    )
    return directory


def test_run_writes_pilot_format_results_records_and_manifest(run_dir):
    manifest = json.loads((run_dir / "manifest.json").read_text())
    assert manifest["status"] == "completed"
    assert manifest["cost_status"] == "realized"
    assert manifest["stream_check"]["keys_checked"] == 3 * 2 * 5 + 2 * 3 * 5
    for name, state in manifest["conditions"].items():
        assert state["completed_campaigns"] == 2
        assert sha256_file(run_dir / name / "records.jsonl") == state["records_sha256"]
    campaign = run_dir / "heavy_tail" / "campaigns" / "0002"
    record = json.loads((campaign / "record.json").read_text())
    assert record["stream_keys"]["mixture_event"] == [902, 1, 2, 3]
    assert len(record["methods"]) == 11
    for item in record["methods"]:
        restored = load_campaign_result_files(campaign / item["method"])
        assert restored["manifest"]["cost"] == item["cost"] == len(restored["observations"])
        assert restored["manifest"]["provenance"]["source_sha256"] == record["plan_sha256"]
    with pytest.raises(FileExistsError):
        start_study_run(
            config_path=CONFIG, output_dir=run_dir, conditions=None, methods=None, command="x"
        )
    with pytest.raises(ValueError, match="completed"):
        resume_study_run(output_dir=run_dir, command="x")


def test_parallel_run_writes_the_same_files_as_the_serial_run(run_dir, tmp_path):
    parallel = tmp_path / "run"
    manifest = start_study_run(
        config_path=CONFIG,
        output_dir=parallel,
        conditions=None,
        methods=None,
        command="test",
        workers=2,
    )
    assert manifest["status"] == "completed"
    serial_files = sorted(p.relative_to(run_dir) for p in run_dir.rglob("*") if p.is_file())
    for relative in serial_files:
        if relative.parts[0] in ("manifest.json", "working-tree.patch", "config-snapshot.json"):
            continue  # run-level files hold timestamps, commands and the working tree
        assert (parallel / relative).read_bytes() == (run_dir / relative).read_bytes(), relative


def test_resume_redoes_an_interrupted_campaign_identically(tmp_path):
    run = tmp_path / "run"
    start_study_run(
        config_path=CONFIG,
        output_dir=run,
        conditions=("dependence",),
        methods=("chow_robbins", "fixed_budget"),
        command="test",
    )
    campaign = run / "dependence" / "campaigns" / "0002"
    original = (campaign / "record.json").read_text()
    (campaign / "record.json").unlink()
    (run / "dependence" / "records.jsonl").unlink()
    manifest = json.loads((run / "manifest.json").read_text())
    manifest["status"] = "failed"
    (run / "manifest.json").write_text(json.dumps(manifest))
    resumed = resume_study_run(output_dir=run, command="resume")
    assert resumed["status"] == "completed"
    assert [a["command"] for a in resumed["attempts"]] == ["test", "resume"]
    assert (run / "dependence" / "campaigns" / "0002.interrupted-1" / "plan.json").exists()
    assert (campaign / "record.json").read_text() == original


def test_evaluation_accepts_prefixes_and_keeps_roles(run_dir):
    config, _ = load_run_config(run_dir)
    for prefix in (1, 2):
        records = {
            c.name: load_condition_records(run_dir, c.name, prefix) for c in config.conditions
        }
        evaluation = evaluate_study(config, records)
        for condition in evaluation["conditions"]:
            assert condition["campaign_count"] == prefix
            methods = {m["name"]: m for m in condition["methods"]}
            fixed = methods["fixed_budget"]
            assert fixed["a5"]["state"] is None
            assert fixed["a5"]["reason"] == "outside_a5_scope"
            assert fixed["cost"]["mean"]["mean"] == condition["n_max"]
            assert condition["excluded_methods"][0]["a5"]["state"] == INCOMPATIBLE
            assert len(condition["selection"]["comparison_set"]) == 10
            for method in methods.values():
                s1 = method["requirements"]["S1"]
                assert s1["successes"] == method["status_counts"].get("completed", 0)
    with pytest.raises(ValueError, match="not complete"):
        load_condition_records(run_dir, "nominal", 3)


def test_technical_failure_keeps_evidence_and_stops_the_run(tmp_path, monkeypatch):
    from sandbox_aero.study import conditioned_route
    from sandbox_aero.study.campaign_run import StudyTechnicalFailure

    real = conditioned_route.execute_conditioned_sample

    def flaky(sample):
        if sample.sample_id == 7:
            raise RuntimeError("simulated scenario crash")
        return real(sample)

    monkeypatch.setattr(conditioned_route, "execute_conditioned_sample", flaky)
    run = tmp_path / "run"
    with pytest.raises(StudyTechnicalFailure, match="chow_robbins"):
        start_study_run(
            config_path=CONFIG,
            output_dir=run,
            conditions=("nominal",),
            methods=("chow_robbins",),
            command="test",
        )
    manifest = json.loads((run / "manifest.json").read_text())
    assert manifest["status"] == "failed"
    assert manifest["conditions"]["nominal"]["completed_campaigns"] == 1
    evidence = run / "nominal" / "campaigns" / "0001"
    record = json.loads((evidence / "record.json").read_text())["methods"][0]
    assert (record["status"], record["cost"]) == ("failed", 6)
    assert "simulated scenario crash" in record["error"]
    assert not (run / "nominal" / "campaigns" / "0002").exists()
