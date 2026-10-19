import hashlib
import json

import pandas as pd
import pytest

from sandbox_aero.cli import main
from sandbox_aero.sampling import SamplingPlanConfig, generate_sampling_plan
from sandbox_aero.sampling.campaign_plans import (
    CampaignPlansConfig,
    load_campaign_plan,
    write_campaign_plans,
)
from sandbox_aero.sampling.plans import SAMPLING_PLAN_COLUMNS


def test_saved_campaigns_preserve_generator_values_and_are_reproducible(tmp_path):
    config = CampaignPlansConfig(3, SamplingPlanConfig("mc", 300, 2026))
    paths = write_campaign_plans(config, tmp_path / "plans")
    repeated = write_campaign_plans(config, tmp_path / "repeated")

    for campaign_id, (path, duplicate) in enumerate(zip(paths, repeated, strict=True), 1):
        plan = load_campaign_plan(path)
        expected = generate_sampling_plan(SamplingPlanConfig("mc", 300, 2025 + campaign_id))
        pd.testing.assert_frame_equal(plan[SAMPLING_PLAN_COLUMNS], expected, check_exact=True)
        assert plan["campaign_id"].eq(campaign_id).all()
        assert plan["campaign_seed"].eq(2025 + campaign_id).all()
        assert path.read_bytes() == duplicate.read_bytes()
    assert not load_campaign_plan(paths[0])["seed"].equals(load_campaign_plan(paths[1])["seed"])
    manifest = json.loads((tmp_path / "plans/manifest.json").read_text())
    assert manifest["config"]["plan_config"]["altitude_range"]["lower"] == 10_000
    for artifact in manifest["artifacts"]:
        assert (
            artifact["sha256"]
            == hashlib.sha256((tmp_path / "plans" / artifact["file"]).read_bytes()).hexdigest()
        )


def test_cli_generates_and_imports_inputs_without_simulating(tmp_path, capsys, monkeypatch):
    def unexpected_execution(*args, **kwargs):
        raise AssertionError("plan preparation must not execute a scenario")

    monkeypatch.setattr("sandbox_aero.cli.run_route_scenario", unexpected_execution)
    monkeypatch.setattr("sandbox_aero.cli.execute_sampling_plan_in_batches", unexpected_execution)
    output_dir = tmp_path / "plans"
    args = [
        "generate-campaign-plans",
        "--method",
        "mc",
        "--campaign-count",
        "2",
        "--sample-count",
        "300",
        "--seed",
        "2026",
        "--output-dir",
        str(output_dir),
    ]
    assert main(args) == 0
    path = output_dir / "campaign_0001.csv"
    before = path.read_bytes()
    assert main(["inspect-campaign-plan", "--input-csv", str(path)]) == 0
    assert "simulations executed: 0" in capsys.readouterr().out
    with pytest.raises(SystemExit) as error:
        main(args)
    assert error.value.code == 2
    assert path.read_bytes() == before


@pytest.mark.parametrize(
    ("column", "value"),
    [
        ("seed", "1.5"),
        ("seed", "-1"),
        ("seed", "9223372036854775808"),
        ("sample_id", "1"),
        ("campaign_seed", "999"),
        ("campaign_id", "0"),
        ("sampling_method", "lhs"),
        ("altitude_ft", "nan"),
        ("speed_kt", "inf"),
        ("speed_kt", "0"),
    ],
)
def test_import_rejects_invalid_or_mixed_campaign_inputs(tmp_path, column, value):
    path = write_campaign_plans(
        CampaignPlansConfig(1, SamplingPlanConfig("mc", 3, 2026)), tmp_path / "plans"
    )[0]
    plan = pd.read_csv(path, dtype=str)
    plan.loc[1, column] = value
    bad_path = tmp_path / "invalid.csv"
    plan.to_csv(bad_path, index=False)
    with pytest.raises(ValueError):
        load_campaign_plan(bad_path)


def test_import_rejects_missing_columns_and_empty_plans(tmp_path):
    path = tmp_path / "invalid.csv"
    path.write_text("sample_id,seed\n1,2026\n")
    with pytest.raises(ValueError, match="columns"):
        load_campaign_plan(path)
    path.write_text("")
    with pytest.raises(ValueError, match="invalid campaign plan CSV"):
        load_campaign_plan(path)


@pytest.mark.parametrize("count", [0, -1, True])
def test_invalid_campaign_count_does_not_create_outputs(tmp_path, count):
    with pytest.raises(ValueError, match="campaign_count"):
        config = CampaignPlansConfig(count, SamplingPlanConfig("mc", 3, 2026))
        write_campaign_plans(config, tmp_path / "plans")
    assert not (tmp_path / "plans").exists()


def test_lhs_plans_persist_and_load_like_mc(tmp_path):
    path = write_campaign_plans(
        CampaignPlansConfig(1, SamplingPlanConfig("lhs", 6, 2026)), tmp_path / "plans"
    )[0]

    loaded = load_campaign_plan(path)

    expected = generate_sampling_plan(SamplingPlanConfig("lhs", 6, 2026))
    pd.testing.assert_frame_equal(loaded.loc[:, expected.columns], expected, check_exact=True)


def test_import_rejects_unregistered_sampling_method(tmp_path):
    path = write_campaign_plans(
        CampaignPlansConfig(1, SamplingPlanConfig("mc", 3, 2026)), tmp_path / "plans"
    )[0]
    plan = pd.read_csv(path, dtype=str)
    plan["sampling_method"] = "sobol"
    plan.to_csv(path, index=False)

    with pytest.raises(ValueError, match="registered sampling_method"):
        load_campaign_plan(path)
