import numpy as np
import pandas as pd
import pytest

from sandbox_aero.sampling import SamplingPlanConfig, SamplingRange, generate_sampling_plan
from sandbox_aero.sampling.plans import SAMPLING_METHODS, latin_hypercube_points, monte_carlo_points

EXPECTED_PLAN_COLUMNS = [
    "sampling_method",
    "sample_id",
    "altitude_ft",
    "speed_kt",
    "seed",
]
SUPPORTED_METHODS = ("lhs", "mc")


@pytest.mark.parametrize("invalid_value", [float("nan"), float("inf"), float("-inf")])
def test_sampling_range_rejects_non_finite_lower(invalid_value):
    with pytest.raises(ValueError, match="lower must be finite"):
        SamplingRange(invalid_value, 1.0)


@pytest.mark.parametrize("invalid_value", [float("nan"), float("inf"), float("-inf")])
def test_sampling_range_rejects_non_finite_upper(invalid_value):
    with pytest.raises(ValueError, match="upper must be finite"):
        SamplingRange(0.0, invalid_value)


def test_sampling_range_rejects_equal_bounds():
    with pytest.raises(ValueError, match="upper must be greater than lower"):
        SamplingRange(lower=100.0, upper=100.0)


def test_sampling_range_rejects_upper_below_lower():
    with pytest.raises(ValueError, match="upper must be greater than lower"):
        SamplingRange(lower=100.0, upper=99.0)


@pytest.mark.parametrize("sampling_method", ["grid", "sobol", "", "LHS"])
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


@pytest.mark.parametrize("sampling_method", SUPPORTED_METHODS)
def test_sampling_plan_returns_required_ordered_schema_and_row_count(sampling_method):
    sample_count = 7
    config = SamplingPlanConfig(
        sampling_method=sampling_method,
        sample_count=sample_count,
        seed=2026,
    )

    plan = generate_sampling_plan(config)

    assert len(plan) == sample_count
    assert list(plan.columns) == EXPECTED_PLAN_COLUMNS
    assert plan["sampling_method"].to_list() == [sampling_method] * sample_count


@pytest.mark.parametrize("sampling_method", SUPPORTED_METHODS)
def test_sampling_plan_is_reproducible_for_same_config(sampling_method):
    config = SamplingPlanConfig(
        sampling_method=sampling_method,
        sample_count=10,
        seed=2026,
    )

    first_plan = generate_sampling_plan(config)
    second_plan = generate_sampling_plan(config)

    pd.testing.assert_frame_equal(first_plan, second_plan)


@pytest.mark.parametrize("sampling_method", SUPPORTED_METHODS)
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

    same_sampled_values = first_plan[["altitude_ft", "speed_kt"]].equals(
        second_plan[["altitude_ft", "speed_kt"]]
    )
    same_sample_seeds = first_plan["seed"].equals(second_plan["seed"])
    assert not (same_sampled_values and same_sample_seeds)


@pytest.mark.parametrize("sampling_method", SUPPORTED_METHODS)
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


@pytest.mark.parametrize("sampling_method", SUPPORTED_METHODS)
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


@pytest.mark.parametrize("sampling_method", SUPPORTED_METHODS)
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


@pytest.mark.parametrize("sampling_method", SUPPORTED_METHODS)
def test_sampling_plan_uses_default_alias_ranges(sampling_method):
    default_altitude_range = SamplingRange(10_000.0, 35_000.0)
    default_speed_range = SamplingRange(350.0, 550.0)
    config = SamplingPlanConfig(
        sampling_method=sampling_method,
        sample_count=12,
        seed=2026,
    )

    plan = generate_sampling_plan(config)

    assert (
        plan["altitude_ft"]
        .between(
            default_altitude_range.lower,
            default_altitude_range.upper,
        )
        .all()
    )
    assert plan["speed_kt"].between(default_speed_range.lower, default_speed_range.upper).all()


def test_lhs_and_mc_share_the_same_public_dataframe_contract():
    sample_count = 6
    lhs_plan = generate_sampling_plan(
        SamplingPlanConfig(sampling_method="lhs", sample_count=sample_count, seed=2026)
    )
    mc_plan = generate_sampling_plan(
        SamplingPlanConfig(sampling_method="mc", sample_count=sample_count, seed=2026)
    )

    assert list(lhs_plan.columns) == list(mc_plan.columns) == EXPECTED_PLAN_COLUMNS
    assert len(lhs_plan) == len(mc_plan) == sample_count
    assert lhs_plan["sample_id"].to_list() == mc_plan["sample_id"].to_list()
    assert pd.api.types.is_integer_dtype(lhs_plan["seed"])
    assert pd.api.types.is_integer_dtype(mc_plan["seed"])


def test_generate_sampling_plan_future_cli_path_has_no_filesystem_or_scenario_side_effects(
    tmp_path,
    monkeypatch,
):
    monkeypatch.chdir(tmp_path)
    config = SamplingPlanConfig(sampling_method="lhs", sample_count=3, seed=2026)

    plan = generate_sampling_plan(config)

    assert list(plan.columns) == EXPECTED_PLAN_COLUMNS
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize("generator", [monte_carlo_points, latin_hypercube_points])
def test_point_generators_return_unit_square_points(generator):
    points = generator(7, np.random.default_rng(2026))

    assert points.shape == (7, 2)
    assert ((points >= 0) & (points < 1)).all()


def test_latin_hypercube_places_one_point_per_stratum_in_each_dimension():
    count = 10
    points = latin_hypercube_points(count, np.random.default_rng(2026))

    for dimension in range(points.shape[1]):
        strata = np.floor(points[:, dimension] * count).astype(int)
        assert sorted(strata) == list(range(count))


def test_registered_sampling_methods_are_the_supported_config_values():
    assert set(SAMPLING_METHODS) == {"lhs", "mc"}
    assert SAMPLING_METHODS["lhs"] is latin_hypercube_points


@pytest.mark.parametrize("generator", [monte_carlo_points, latin_hypercube_points])
def test_generators_accept_any_dimension_and_default_to_two(generator):
    points = generator(64, np.random.default_rng(2026), 3)
    assert points.shape == (64, 3)
    assert ((points >= 0.0) & (points < 1.0)).all()
    np.testing.assert_array_equal(
        generator(64, np.random.default_rng(2026)), generator(64, np.random.default_rng(2026), 2)
    )
