import pytest

import sandbox_aero.sampling.plans as plans
from sandbox_aero.experiments.procedure_execution import SampleInput, SampleSource
from sandbox_aero.sampling.campaign_plans import (
    CampaignPlansConfig,
    load_campaign_plan,
    write_campaign_plans,
)
from sandbox_aero.sampling.campaign_source import CampaignSource, load_route_campaign_source
from sandbox_aero.sampling.plans import SamplingPlanConfig
from sandbox_aero.scenarios.route_execution import execute_route_sample
from sandbox_aero.scenarios.route_scenario import RouteScenarioInput, run_route_scenario


def test_csv_source_preserves_inputs_across_requests_and_isolated_cursors(tmp_path, monkeypatch):
    paths = write_campaign_plans(
        CampaignPlansConfig(2, SamplingPlanConfig("mc", 5, 2026)), tmp_path / "plans"
    )
    expected = load_campaign_plan(paths[1])
    original = paths[1].read_bytes()

    def unexpected_generation(*args, **kwargs):
        raise AssertionError("loading a source must not regenerate inputs")

    monkeypatch.setattr(plans, "generate_sampling_plan", unexpected_generation)
    monkeypatch.setattr(
        "sandbox_aero.sampling.campaign_plans.generate_sampling_plan", unexpected_generation
    )
    monkeypatch.setattr(
        "sandbox_aero.scenarios.route_execution.run_route_scenario", unexpected_generation
    )
    source: SampleSource = load_route_campaign_source(paths[1])
    other = load_route_campaign_source(paths[1])
    samples = source.take(2) + source.take(3)

    assert source.remaining == 0
    assert other.remaining == 5
    assert other.take(2) == samples[:2]
    assert paths[1].read_bytes() == original
    for sample, row in zip(samples, expected.itertuples(index=False), strict=True):
        assert (sample.campaign_id, sample.campaign_seed, sample.sample_id, sample.seed) == (
            row.campaign_id,
            row.campaign_seed,
            row.sample_id,
            row.seed,
        )
        assert sample.payload.altitude_ft == row.altitude_ft
        assert sample.payload.speed_kt == row.speed_kt
    with pytest.raises(ValueError, match="remaining"):
        source.take(1)
    assert source.remaining == 0


def test_loaded_source_executes_same_native_results_without_batch_reset(tmp_path):
    path = write_campaign_plans(
        CampaignPlansConfig(1, SamplingPlanConfig("mc", 3, 2026)), tmp_path / "plans"
    )[0]
    source = load_route_campaign_source(path, route_distance_nm=75.0)
    samples = source.take(1) + source.take(2)
    for sample in samples:
        result = execute_route_sample(sample)
        expected = run_route_scenario(
            RouteScenarioInput(
                altitude_ft=sample.payload.altitude_ft,
                speed_kt=sample.payload.speed_kt,
                route_distance_nm=75.0,
                seed=sample.seed,
            )
        )
        assert result.sample is sample
        assert result.diagnostics == expected


@pytest.mark.parametrize("count", [0, -1, True, 1.5, 3])
def test_invalid_request_does_not_advance_cursor(count):
    samples = tuple(
        SampleInput(campaign_id=1, campaign_seed=0, sample_id=i, seed=i, payload=-float(i))
        for i in (1, 2)
    )
    source = CampaignSource(samples)
    with pytest.raises(ValueError):
        source.take(count)
    assert source.remaining == 2
    assert source.take(2) == samples


@pytest.mark.parametrize("ids", [(1, 1), (2, 1)])
def test_memory_source_rejects_duplicate_or_reordered_identity(ids):
    with pytest.raises(ValueError, match="IDs"):
        CampaignSource(
            SampleInput(campaign_id=1, campaign_seed=0, sample_id=i, seed=0, payload=0) for i in ids
        )


def test_memory_source_rejects_mixed_campaigns():
    with pytest.raises(ValueError, match="single campaign"):
        CampaignSource(
            SampleInput(campaign_id=i, campaign_seed=0, sample_id=i, seed=0, payload=0)
            for i in (1, 2)
        )


def test_csv_source_propagates_loader_validation(tmp_path):
    path = tmp_path / "invalid.csv"
    path.write_text("sample_id,seed\n1,2026\n")
    with pytest.raises(ValueError, match="columns"):
        load_route_campaign_source(path)
