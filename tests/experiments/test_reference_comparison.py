import dataclasses
import importlib
import os
import sys

import pandas as pd
import pytest

import sandbox_aero.experiments.batch_execution as batch_execution
import sandbox_aero.experiments.stopping_comparison as stopping_comparison
from sandbox_aero.experiments.reference_comparison import (
    DEFAULT_N_REF,
    REFERENCE_COMPARISON_COLUMNS,
    REFERENCE_SUMMARY_COLUMNS,
    ReferenceComparisonConfig,
    ReferenceComparisonResult,
)
from sandbox_aero.experiments.stopping_comparison import (
    FINAL_COMPARISON_COLUMNS,
    build_stopping_comparison,
)
from sandbox_aero.sampling.plans import DEFAULT_ALTITUDE_RANGE, DEFAULT_SPEED_RANGE

EXPECTED_REFERENCE_SUMMARY_COLUMNS = (
    "reference_id",
    "reference_mode",
    "reference_kind",
    "reference_sampling_method",
    "n_ref",
    "reference_seed",
    "altitude_min_ft",
    "altitude_max_ft",
    "speed_min_kt",
    "speed_max_kt",
    "reference_mean_fuel_consumed",
    "reference_min_fuel_consumed",
    "reference_best_sample_id",
    "reference_best_altitude_ft",
    "reference_best_speed_kt",
)
EXPECTED_REFERENCE_APPEND_COLUMNS = (
    "reference_id",
    "reference_mode",
    "reference_kind",
    "reference_sampling_method",
    "n_ref",
    "campaign_mean_fuel_consumed",
    "reference_mean_fuel_consumed",
    "reference_error",
    "reference_absolute_error",
    "campaign_min_fuel_consumed",
    "reference_min_fuel_consumed",
    "minimum_fuel_error",
    "minimum_fuel_absolute_error",
    "campaign_best_altitude_ft",
    "campaign_best_speed_kt",
    "reference_best_altitude_ft",
    "reference_best_speed_kt",
    "best_region_distance",
    "cost_reduction",
)
REFERENCE_ONLY_COLUMNS = {
    "reference_id",
    "reference_mode",
    "reference_kind",
    "reference_sampling_method",
    "n_ref",
    "reference_mean_fuel_consumed",
    "reference_error",
    "cost_reduction",
    "best_region_distance",
}


def test_config_accepts_valid_smoke_configuration_with_explicit_seeds_and_methods():
    config = ReferenceComparisonConfig(
        sample_count=6,
        batch_size=3,
        campaign_seed=2026,
        reference_sample_count=12,
        reference_seed=3026,
        reference_mode="smoke",
        sampling_methods=("lhs", "mc"),
        n_min=3,
        fixed_budget=6,
    )

    assert config.sample_count == 6
    assert config.batch_size == 3
    assert config.campaign_seed == 2026
    assert config.reference_sample_count == 12
    assert config.reference_seed == 3026
    assert config.reference_mode == "smoke"
    assert config.sampling_methods == ("lhs", "mc")
    assert config.fixed_budget == 6


def test_config_accepts_valid_full_configuration_with_explicit_reference_size():
    config = ReferenceComparisonConfig(
        sample_count=1000,
        batch_size=50,
        campaign_seed=2026,
        reference_sample_count=DEFAULT_N_REF,
        reference_seed=3026,
        reference_mode="full",
        sampling_methods=("lhs",),
    )

    assert config.reference_mode == "full"
    assert config.reference_sample_count == DEFAULT_N_REF
    assert config.sampling_methods == ("lhs",)


def test_config_defaults_preserve_stopping_compatible_fields_and_sampling_ranges():
    config = ReferenceComparisonConfig()
    customized_config = ReferenceComparisonConfig(
        reference_mode="smoke",
        reference_sample_count=12,
        relative_epsilon=0.03,
        asapy_threshold=0.04,
    )

    assert config.relative_epsilon == pytest.approx(0.02)
    assert config.asapy_threshold == pytest.approx(0.02)
    assert customized_config.relative_epsilon == pytest.approx(0.03)
    assert customized_config.asapy_threshold == pytest.approx(0.04)
    assert config.altitude_range is DEFAULT_ALTITUDE_RANGE
    assert config.speed_range is DEFAULT_SPEED_RANGE
    assert config.sampling_methods == ("lhs", "mc")


def test_config_is_immutable():
    config = ReferenceComparisonConfig(reference_mode="smoke", reference_sample_count=12)

    with pytest.raises(dataclasses.FrozenInstanceError):
        config.reference_mode = "development"


@pytest.mark.parametrize(
    ("field_name", "value", "message"),
    [
        ("sample_count", 0, "sample_count must be positive"),
        ("sample_count", True, "sample_count must be an integer"),
        ("batch_size", 0, "batch_size must be positive"),
        ("batch_size", False, "batch_size must be an integer"),
        ("campaign_seed", 0, "campaign_seed must be positive"),
        ("campaign_seed", True, "campaign_seed must be an integer"),
        ("reference_seed", 0, "reference_seed must be positive"),
        ("reference_seed", False, "reference_seed must be an integer"),
        ("reference_sample_count", 0, "reference_sample_count must be positive"),
        ("reference_sample_count", True, "reference_sample_count must be an integer"),
    ],
)
def test_non_positive_or_boolean_integer_fields_raise_descriptive_value_errors(
    field_name,
    value,
    message,
):
    kwargs = {"reference_mode": "smoke", "reference_sample_count": 12, field_name: value}

    with pytest.raises(ValueError, match=message):
        ReferenceComparisonConfig(**kwargs)


@pytest.mark.parametrize(
    ("kwargs", "message"),
    [
        ({"sampling_methods": ()}, "sampling_methods must not be empty"),
        ({"sampling_methods": ("lhs", "lhs")}, "sampling_methods.*duplicate"),
        ({"sampling_methods": ("lhs", "grid")}, "sampling_methods.*unsupported.*grid"),
        ({"sampling_methods": None}, "sampling_methods must be an iterable"),
    ],
)
def test_invalid_sampling_methods_raise_descriptive_value_errors(kwargs, message):
    with pytest.raises(ValueError, match=message):
        ReferenceComparisonConfig(
            reference_mode="smoke",
            reference_sample_count=12,
            **kwargs,
        )


def test_reduced_reference_sample_count_cannot_be_labeled_full():
    with pytest.raises(ValueError, match="reference_mode='full'.*5000"):
        ReferenceComparisonConfig(reference_sample_count=12, reference_mode="full")


@pytest.mark.parametrize("reference_mode", ["", "draft", True])
def test_reference_mode_must_be_supported_safe_label(reference_mode):
    with pytest.raises(ValueError, match="reference_mode"):
        ReferenceComparisonConfig(reference_mode=reference_mode, reference_sample_count=12)


@pytest.mark.parametrize(
    ("kwargs", "message"),
    [
        ({"n_min": 0}, "n_min must be positive"),
        ({"n_min": True}, "n_min must be an integer"),
        ({"n_min": 7, "sample_count": 6}, "n_min must be less than or equal"),
        ({"k_confirm": 0}, "k_confirm must be positive"),
        ({"fixed_budget": 0}, "fixed_budget must be positive"),
        ({"fixed_budget": True}, "fixed_budget must be an integer"),
        (
            {"fixed_budget": 7, "sample_count": 6, "n_min": 6},
            "fixed_budget must be less than or equal",
        ),
        ({"confidence_level": 1.0}, "confidence_level must be between 0 and 1"),
        ({"relative_epsilon": 0.0}, "relative_epsilon must be positive"),
        ({"asapy_threshold": 0.0}, "asapy_threshold must be positive"),
    ],
)
def test_stopping_compatible_fields_are_validated_at_config_boundary(kwargs, message):
    with pytest.raises(ValueError, match=message):
        ReferenceComparisonConfig(
            reference_mode="smoke",
            reference_sample_count=12,
            **kwargs,
        )


def test_reference_summary_columns_preserve_stable_techspec_order():
    assert REFERENCE_SUMMARY_COLUMNS == EXPECTED_REFERENCE_SUMMARY_COLUMNS


def test_reference_comparison_columns_extend_final_comparison_without_duplicate_samples_used():
    assert REFERENCE_COMPARISON_COLUMNS[: len(FINAL_COMPARISON_COLUMNS)] == FINAL_COMPARISON_COLUMNS
    assert REFERENCE_COMPARISON_COLUMNS[len(FINAL_COMPARISON_COLUMNS) :] == (
        EXPECTED_REFERENCE_APPEND_COLUMNS
    )
    assert REFERENCE_COMPARISON_COLUMNS.count("samples_used") == 1
    assert len(REFERENCE_COMPARISON_COLUMNS) == len(set(REFERENCE_COMPARISON_COLUMNS))


def test_result_stores_dataframes_without_writing_files(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    before_entries = set(os.listdir(tmp_path))
    reference_summary = pd.DataFrame(columns=REFERENCE_SUMMARY_COLUMNS)
    reference_comparison = pd.DataFrame(columns=REFERENCE_COMPARISON_COLUMNS)

    result = ReferenceComparisonResult(
        reference_summary=reference_summary,
        reference_comparison=reference_comparison,
    )

    after_entries = set(os.listdir(tmp_path))
    assert after_entries == before_entries == set()
    assert result.reference_summary is reference_summary
    assert result.reference_comparison is reference_comparison


@pytest.mark.parametrize(
    ("field_name", "value", "message"),
    [
        ("reference_summary", [], "reference_summary must be a pandas DataFrame"),
        ("reference_comparison", [], "reference_comparison must be a pandas DataFrame"),
    ],
)
def test_result_rejects_non_dataframe_outputs(field_name, value, message):
    kwargs = {
        "reference_summary": pd.DataFrame(columns=REFERENCE_SUMMARY_COLUMNS),
        "reference_comparison": pd.DataFrame(columns=REFERENCE_COMPARISON_COLUMNS),
        field_name: value,
    }

    with pytest.raises(ValueError, match=message):
        ReferenceComparisonResult(**kwargs)


def test_importing_reference_comparison_module_is_side_effect_free(capsys, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    calls = []

    def fail_if_sampling_runs(*_args, **_kwargs):
        calls.append("sampling")
        raise AssertionError("reference contract import must not generate sampling plans")

    def fail_if_batch_execution_runs(*_args, **_kwargs):
        calls.append("batch_execution")
        raise AssertionError("reference contract import must not execute campaign batches")

    def fail_if_scenario_runs(*_args, **_kwargs):
        calls.append("scenario")
        raise AssertionError("reference contract import must not execute scenarios")

    monkeypatch.setattr(stopping_comparison, "generate_sampling_plan", fail_if_sampling_runs)
    monkeypatch.setattr(
        stopping_comparison,
        "execute_sampling_plan_in_batches",
        fail_if_batch_execution_runs,
    )
    monkeypatch.setattr(batch_execution, "run_route_scenario", fail_if_scenario_runs)
    sys.modules.pop("sandbox_aero.experiments.reference_comparison", None)
    sys.modules.pop("sandbox_aero.cli", None)

    module = importlib.import_module("sandbox_aero.experiments.reference_comparison")
    captured = capsys.readouterr()

    assert module.__all__ == (
        "DEFAULT_N_REF",
        "DEFAULT_REFERENCE_MODE",
        "DEFAULT_REFERENCE_SEED",
        "REFERENCE_COMPARISON_COLUMNS",
        "REFERENCE_KIND_EMPIRICAL_HIGH_SAMPLING_APPROXIMATION",
        "REFERENCE_SUMMARY_COLUMNS",
        "SUPPORTED_REFERENCE_MODES",
        "ReferenceComparisonConfig",
        "ReferenceComparisonResult",
    )
    assert "sandbox_aero.cli" not in sys.modules
    assert calls == []
    assert captured.out == ""
    assert captured.err == ""
    assert list(tmp_path.iterdir()) == []


def test_existing_stopping_comparison_outputs_remain_stopping_only_after_reference_import():
    importlib.import_module("sandbox_aero.experiments.reference_comparison")

    result = build_stopping_comparison(sample_count=6, batch_size=3, seed=2026, n_min=3)

    assert REFERENCE_ONLY_COLUMNS.isdisjoint(result.final_comparison.columns)
    assert REFERENCE_ONLY_COLUMNS.isdisjoint(result.batch_history.columns)
    assert stopping_comparison.REFERENCE_COMPARISON_COLUMNS == {
        "reference_error",
        "n_ref",
        "cost_reduction",
        "best_region_distance",
    }
