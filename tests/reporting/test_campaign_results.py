import hashlib
import json

import pytest

from sandbox_aero.experiments.campaign_runner import CampaignConfig, run_campaign
from sandbox_aero.experiments.procedure_execution import Observation, SampleInput
from sandbox_aero.reporting.campaign_results import (
    CampaignProvenance,
    load_campaign_result_files,
    write_campaign_result,
)
from sandbox_aero.sampling.campaign_source import CampaignSource
from sandbox_aero.stopping.fixed_budget_procedure import FixedBudgetConfig, FixedBudgetProcedure


def test_export_round_trip_without_execution_and_overwrite(tmp_path):
    calls = []

    def executor(sample):
        calls.append(sample.sample_id)
        return Observation(sample, 1.2345678901234567, None)

    result = run_campaign(
        CampaignConfig(1, 2026, "scalar", "fixed", 2),
        source=CampaignSource([SampleInput(1, 2026, 1, 7, {"x": 0.1})]),
        executor=executor,
        procedure=FixedBudgetProcedure(FixedBudgetConfig(1)),
    )
    provenance = CampaignProvenance(
        "memory", hashlib.sha256(b"memory").hexdigest(), "dirty", "v1", "v1", {"sample_count": 1}
    )
    path = tmp_path / "result"
    write_campaign_result(result, path, provenance=provenance)
    restored = load_campaign_result_files(path)
    assert calls == [1]
    assert float(restored["observations"][0]["response"]) == result.observations[0].response
    assert json.loads(restored["observations"][0]["payload_json"]) == {"x": 0.1}
    assert restored["outcome"]["interval"] is None
    assert restored["manifest"]["provenance"]["source_sha256"] == provenance.source_sha256
    before = (path / "manifest.json").read_bytes()
    with pytest.raises(FileExistsError):
        write_campaign_result(result, path, provenance=provenance)
    assert (path / "manifest.json").read_bytes() == before
    (path / "outcome.json").write_text("null")
    with pytest.raises(ValueError, match="hash"):
        load_campaign_result_files(path)


def test_failed_export_leaves_explicit_incomplete_marker(tmp_path, monkeypatch):
    result = run_campaign(
        CampaignConfig(1, 0, "scalar", "fixed", 1),
        source=CampaignSource([]),
        executor=lambda sample: None,
        procedure=FixedBudgetProcedure(FixedBudgetConfig(1)),
    )
    from pathlib import Path

    original = Path.write_text

    def fail(path, *args, **kwargs):
        if path.name == "events.json":
            raise OSError("disk full")
        return original(path, *args, **kwargs)

    monkeypatch.setattr(Path, "write_text", fail)
    path = tmp_path / "result"
    with pytest.raises(OSError, match="disk full"):
        write_campaign_result(
            result, path, provenance=CampaignProvenance("memory", "0" * 64, "dirty", "v1", "v1", {})
        )
    assert (path / "INCOMPLETE").exists()
    with pytest.raises(ValueError, match="incomplete"):
        load_campaign_result_files(path)


@pytest.mark.parametrize(
    ("mode", "cost_status"), [("operational_stop", "realized"), ("replay", "virtual")]
)
def test_manifest_records_evaluation_mode_and_cost_status(tmp_path, mode, cost_status):
    result = run_campaign(
        CampaignConfig(1, 2026, "scalar", "fixed", 1),
        source=CampaignSource([SampleInput(1, 2026, 1, 7, {"x": 0.1})]),
        executor=lambda sample: Observation(sample, 1.0, None),
        procedure=FixedBudgetProcedure(FixedBudgetConfig(1)),
    )
    provenance = CampaignProvenance(
        "memory", hashlib.sha256(b"m").hexdigest(), "rev", "v1", "v1", {}, evaluation_mode=mode
    )

    write_campaign_result(result, tmp_path / "result", provenance=provenance)

    manifest = load_campaign_result_files(tmp_path / "result")["manifest"]
    assert manifest["provenance"]["evaluation_mode"] == mode
    assert manifest["cost_status"] == cost_status


def test_provenance_rejects_unknown_evaluation_mode():
    with pytest.raises(ValueError, match="evaluation_mode"):
        CampaignProvenance(
            "memory", hashlib.sha256(b"m").hexdigest(), "rev", "v1", "v1", {}, evaluation_mode="x"
        )
