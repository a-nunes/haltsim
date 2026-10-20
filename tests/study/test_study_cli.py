import json
from pathlib import Path

import pytest

from sandbox_aero.cli import main

CONFIG = Path(__file__).parents[1] / "fixtures" / "study-config-reduced.json"


def test_study_cli_runs_campaign_evaluation_and_reference(tmp_path, capsys):
    run_dir, evaluation = tmp_path / "run", tmp_path / "evaluation"
    campaign = [
        "study-campaign", "--config", str(CONFIG), "--output-dir", str(run_dir),
        "--conditions", "nominal", "--methods", "chow_robbins", "asapy_relative_change",
        "fixed_budget",
    ]  # fmt: skip
    assert main(campaign) == 0
    assert "nominal: 2 campaigns" in capsys.readouterr().out
    with pytest.raises(SystemExit) as refused:
        main(campaign)
    assert refused.value.code == 2
    evaluate = ["study-evaluate", "--run-dir", str(run_dir), "--output-dir", str(evaluation)]
    assert main([*evaluate, "--campaigns", "1"]) == 0
    summary = json.loads((evaluation / "summary.json").read_text())
    assert summary["conditions"][0]["campaign_count"] == 1
    assert [m["name"] for m in summary["conditions"][0]["methods"]] == [
        "chow_robbins",
        "asapy_relative_change",
        "fixed_budget",
    ]
    manifest = json.loads((evaluation / "manifest.json").read_text())
    assert manifest["inputs"]["command"].startswith("sandbox-aero study-evaluate")
    reference = tmp_path / "ref"
    argv = ["study-reference", "--config", str(CONFIG), "--output-dir", str(reference)]
    assert main([*argv, "--conditions", "dependence"]) == 0
    assert (reference / "dependence" / "final" / "summary.json").exists()
    with pytest.raises(SystemExit):
        main(["study-resume", "--run-dir", str(run_dir)])
