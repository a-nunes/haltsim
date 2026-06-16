import numpy as np
import pandas as pd
import pytest

from sandbox_aero.sampling import SamplingPlanConfig, SamplingRange, generate_sampling_plan
from sandbox_aero.sampling.plans import (
    DEFAULT_ALTITUDE_RANGE,
    DEFAULT_SPEED_RANGE,
    SAMPLING_PLAN_COLUMNS,
)


@pytest.mark.parametrize("invalid_value", [float("nan"), float("inf"), float("-inf")])
def test_sampling_range_rejects_non_finite_lower(invalid_value):
    with pytest.raises(ValueError, match="lower must be finite"):
        SamplingRange(invalid_value, 1.0)


@pytest.mark.parametrize("invalid_value", [float("nan"), float("inf"), float("-inf")])
def test_sampling_range_rejects_non_finite_upper(invalid_value):
    with pytest.raises(ValueError, match="upper must be finite"):
        SamplingRange(0.0, invalid_value)


@pytest.mark.parametrize("upper", [0.0, -1.0])
def test_sampling_range_rejects_upper_not_greater_than_lower(upper):
    with pytest.raises(ValueError, match="upper must be greater than lower"):
        SamplingRange(0.0, upper)


@pytest.mark.parametrize("sampling_method", ["sobol", "", "LHS"])
def test_sampling_plan_config_rejects_unsupported_methods(sampling_method):
    with pytest.raises(ValueError, match="sampling_method must be one of"):
        SamplingPlanConfig(sampling_method=sampling_method, sample_count=4, seed=2026)


@pytest.mark.parametrize("sample_count", [0, -1])
def test_sampling_plan_config_rejects_non_positive_sample_count(sample_count):
    with pytest.raises(ValueError, match="sample_count must be positive"):
        SamplingPlanConfig(sampling_method="lhs", sample_count=sample_count, seed=2026)


def test_sampling_plan_config_rejects_non_integer_sample_count():
    with pytest.raises(ValueError, match="sample_count must be an integer"):
        SamplingPlanConfig(sampling_method="lhs", sample_count=1.5, seed=2026)


def test_sampling_plan_config_rejects_non_integer_seed():
    with pytest.raises(ValueError, match="seed must be an integer"):
        SamplingPlanConfig(sampling_method="lhs", sample_count=4, seed=2026.5)


@pytest.mark.parametrize("sampling_method", ["lhs", "mc"])
def test_sampling_plan_returns_required_ordered_schema_and_row_count(sampling_method):
    sample_count = 7
    config = SamplingPlanConfig(
        sampling_method=sampling_method,
        sample_count=sample_count,
        seed=2026,
    )

    plan = generate_sampling_plan(config)

    assert len(plan) == sample_count
    assert list(plan.columns) == SAMPLING_PLAN_COLUMNS
    assert plan["sampling_method"].to_list() == [sampling_method] * sample_count


@pytest.mark.parametrize("sampling_method", ["lhs", "mc"])
def test_sampling_plan_is_reproducible_for_same_config(sampling_method):
    config = SamplingPlanConfig(
        sampling_method=sampling_method,
        sample_count=10,
        seed=2026,
    )

    first_plan = generate_sampling_plan(config)
    second_plan = generate_sampling_plan(config)

    pd.testing.assert_frame_equal(first_plan, second_plan)


@pytest.mark.parametrize("sampling_method", ["lhs", "mc"])
def test_sampling_plan_changes_with_different_campaign_seed(sampling_method):
    first_config = SamplingPlanConfig(
        sampling_method=sampling_method,
        sample_count=10,
        seed=2026,
    )
    second_config = SamplingPlanConfig(
        sampling_method=sampling_method,
        sample_count=10,
        seed=2027,
    )

    first_plan = generate_sampling_plan(first_config)
    second_plan = generate_sampling_plan(second_config)

    assert not first_plan.equals(second_plan)


@pytest.mark.parametrize("sampling_method", ["lhs", "mc"])
def test_sampling_plan_sample_ids_are_one_based_stable_integers(sampling_method):
    sample_count = 5
    config = SamplingPlanConfig(
        sampling_method=sampling_method,
        sample_count=sample_count,
        seed=2026,
    )

    plan = generate_sampling_plan(config)

    assert plan["sample_id"].to_list() == list(range(1, sample_count + 1))
    assert pd.api.types.is_integer_dtype(plan["sample_id"])


@pytest.mark.parametrize("sampling_method", ["lhs", "mc"])
def test_sampling_plan_values_remain_within_configured_ranges(sampling_method):
    altitude_range = SamplingRange(12_000.0, 18_000.0)
    speed_range = SamplingRange(410.0, 470.0)
    config = SamplingPlanConfig(
        sampling_method=sampling_method,
        sample_count=25,
        seed=2026,
        altitude_range=altitude_range,
        speed_range=speed_range,
    )

    plan = generate_sampling_plan(config)

    assert plan["altitude_ft"].between(altitude_range.lower, altitude_range.upper).all()
    assert plan["speed_kt"].between(speed_range.lower, speed_range.upper).all()


@pytest.mark.parametrize("sampling_method", ["lhs", "mc"])
def test_sampling_plan_seed_values_are_integer_and_deterministic(sampling_method):
    config = SamplingPlanConfig(
        sampling_method=sampling_method,
        sample_count=8,
        seed=2026,
    )

    first_plan = generate_sampling_plan(config)
    second_plan = generate_sampling_plan(config)

    assert pd.api.types.is_integer_dtype(first_plan["seed"])
    assert (first_plan["seed"] >= 0).all()
    assert np.array_equal(first_plan["seed"].to_numpy(), second_plan["seed"].to_numpy())


@pytest.mark.parametrize("sampling_method", ["lhs", "mc"])
def test_sampling_plan_uses_default_alias_ranges(sampling_method):
    config = SamplingPlanConfig(
        sampling_method=sampling_method,
        sample_count=12,
        seed=2026,
    )

    plan = generate_sampling_plan(config)

    assert (
        plan["altitude_ft"]
        .between(
            DEFAULT_ALTITUDE_RANGE.lower,
            DEFAULT_ALTITUDE_RANGE.upper,
        )
        .all()
    )
    assert plan["speed_kt"].between(DEFAULT_SPEED_RANGE.lower, DEFAULT_SPEED_RANGE.upper).all()


def test_generate_sampling_plan_future_cli_path_has_no_filesystem_or_scenario_side_effects(
    tmp_path,
    monkeypatch,
):
    monkeypatch.chdir(tmp_path)
    config = SamplingPlanConfig(sampling_method="lhs", sample_count=3, seed=2026)

    plan = generate_sampling_plan(config)

    assert list(plan.columns) == SAMPLING_PLAN_COLUMNS
    assert list(tmp_path.iterdir()) == []
