import dataclasses
import importlib
import os
import sys

import pandas as pd
import pytest

import sandbox_aero.experiments.batch_execution as batch_execution
import sandbox_aero.experiments.reference_comparison as reference_comparison
import sandbox_aero.experiments.stopping_comparison as stopping_comparison
from sandbox_aero.experiments.batch_execution import BatchExecutionEvidence
from sandbox_aero.experiments.reference_comparison import (
    DEFAULT_N_REF,
    REFERENCE_COMPARISON_COLUMNS,
    REFERENCE_KIND_EMPIRICAL_HIGH_SAMPLING_APPROXIMATION,
    REFERENCE_SUMMARY_COLUMNS,
    ReferenceComparisonConfig,
    ReferenceComparisonResult,
    build_reference_comparison,
    build_reference_summary,
)
from sandbox_aero.experiments.stopping_comparison import (
    FINAL_COMPARISON_COLUMNS,
    build_stopping_comparison,
)
from sandbox_aero.sampling.plans import DEFAULT_ALTITUDE_RANGE, DEFAULT_SPEED_RANGE
from sandbox_aero.stopping.contracts import FINAL_STATE_N_MAX_REACHED, STOP_REASON_N_MAX_REACHED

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


def make_reference_config(**overrides) -> ReferenceComparisonConfig:
    kwargs = {
        "sample_count": 6,
        "batch_size": 3,
        "campaign_seed": 2026,
        "reference_sample_count": 12,
        "reference_seed": 3026,
        "reference_mode": "smoke",
        "sampling_methods": ("lhs", "mc"),
        "n_min": 3,
        "fixed_budget": 6,
    }
    kwargs.update(overrides)
    return ReferenceComparisonConfig(**kwargs)


def make_reference_evidence(
    sampling_method: str,
    *,
    fuels: tuple[float, ...] = (105.0, 95.0, 100.0),
) -> BatchExecutionEvidence:
    sample_results = pd.DataFrame(
        {
            "sampling_method": [sampling_method] * len(fuels),
            "batch_id": [1] * len(fuels),
            "sample_id": list(range(1, len(fuels) + 1)),
            "seed": [11 + index for index in range(len(fuels))],
            "altitude_ft": [12_000.0, 24_000.0, 30_000.0][: len(fuels)],
            "speed_kt": [380.0, 450.0, 520.0][: len(fuels)],
            "fuel_consumed": list(fuels),
        }
    )
    batch_progress = pd.DataFrame(
        {
            "batch_id": [1],
            "planned_sample_count": [len(fuels)],
            "executed_sample_count": [len(fuels)],
            "cumulative_executed_sample_count": [len(fuels)],
            "status": ["completed"],
        }
    )
    return BatchExecutionEvidence(sample_results=sample_results, batch_progress=batch_progress)


def make_final_comparison_row(**overrides) -> dict[str, object]:
    row = {
        "sampling_method": "lhs",
        "evaluation_mode": "replay",
        "stopping_method": "fixed_budget",
        "method_role": "baseline",
        "final_state": "stopped",
        "stop_reason": "fixed_budget_consumed",
        "samples_used": 3,
        "batches_used": 1,
        "final_mean_estimate": 110.0,
        "ci_lower": None,
        "ci_upper": None,
        "ci_half_width": None,
        "relative_half_width": None,
        "relative_change": None,
        "confirmation_count": 0,
        "confidence_level": 0.95,
        "relative_epsilon": 0.02,
        "asapy_threshold": 0.02,
        "n_min": 2,
        "n_max": 4,
        "k_confirm": 2,
    }
    row.update(overrides)
    return row


def make_reference_metric_inputs():
    final_comparison = pd.DataFrame(
        [make_final_comparison_row()],
        columns=FINAL_COMPARISON_COLUMNS,
    )
    sample_results = pd.DataFrame(
        {
            "sampling_method": ["lhs", "lhs", "lhs", "lhs", "mc"],
            "sample_id": [1, 2, 3, 4, 1],
            "altitude_ft": [10_000.0, 20_000.0, 35_000.0, 25_000.0, 15_000.0],
            "speed_kt": [350.0, 450.0, 550.0, 400.0, 380.0],
            "fuel_consumed": [120.0, 90.0, 80.0, 70.0, 10.0],
        }
    )
    reference_summary = pd.DataFrame(
        [
            {
                "reference_id": "empirical_lhs_n12_seed3026",
                "reference_mode": "smoke",
                "reference_kind": REFERENCE_KIND_EMPIRICAL_HIGH_SAMPLING_APPROXIMATION,
                "reference_sampling_method": "lhs",
                "n_ref": 12,
                "reference_seed": 3026,
                "altitude_min_ft": 10_000.0,
                "altitude_max_ft": 35_000.0,
                "speed_min_kt": 350.0,
                "speed_max_kt": 550.0,
                "reference_mean_fuel_consumed": 100.0,
                "reference_min_fuel_consumed": 75.0,
                "reference_best_sample_id": 9,
                "reference_best_altitude_ft": 10_000.0,
                "reference_best_speed_kt": 350.0,
            }
        ],
        columns=REFERENCE_SUMMARY_COLUMNS,
    )
    return final_comparison, sample_results, reference_summary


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


def test_reference_metric_table_calculates_mean_errors_absolute_errors_and_cost():
    final_comparison, sample_results, reference_summary = make_reference_metric_inputs()

    comparison = reference_comparison._build_reference_comparison_table(
        final_comparison,
        sample_results,
        reference_summary,
    )
    row = comparison.iloc[0]

    assert list(comparison.columns) == list(REFERENCE_COMPARISON_COLUMNS)
    assert row["samples_used"] == 3
    assert row["campaign_mean_fuel_consumed"] == pytest.approx(110.0)
    assert row["reference_mean_fuel_consumed"] == pytest.approx(100.0)
    assert row["reference_error"] == pytest.approx(10.0)
    assert row["reference_absolute_error"] == pytest.approx(10.0)
    assert row["minimum_fuel_error"] == pytest.approx(5.0)
    assert row["minimum_fuel_absolute_error"] == pytest.approx(5.0)
    assert row["cost_reduction"] == pytest.approx(1.0 - (3 / 12))
    assert comparison.columns.to_list().count("samples_used") == 1


def test_campaign_minimum_and_best_point_use_method_samples_through_samples_used():
    final_comparison, sample_results, reference_summary = make_reference_metric_inputs()

    comparison = reference_comparison._build_reference_comparison_table(
        final_comparison,
        sample_results,
        reference_summary,
    )
    row = comparison.iloc[0]

    assert row["campaign_min_fuel_consumed"] == pytest.approx(80.0)
    assert row["campaign_best_altitude_ft"] == pytest.approx(35_000.0)
    assert row["campaign_best_speed_kt"] == pytest.approx(550.0)


def test_best_region_distance_uses_normalized_altitude_and_speed_ranges():
    final_comparison, sample_results, reference_summary = make_reference_metric_inputs()

    comparison = reference_comparison._build_reference_comparison_table(
        final_comparison,
        sample_results,
        reference_summary,
    )

    assert comparison.loc[0, "best_region_distance"] == pytest.approx(2**0.5)


def test_reference_metric_table_raises_when_reference_row_is_missing():
    final_comparison, sample_results, reference_summary = make_reference_metric_inputs()
    reference_summary = reference_summary.assign(reference_sampling_method="mc")

    with pytest.raises(ValueError, match="No matching reference row.*sampling_method='lhs'"):
        reference_comparison._build_reference_comparison_table(
            final_comparison,
            sample_results,
            reference_summary,
        )


@pytest.mark.parametrize(
    ("missing_column", "message"),
    [
        ("fuel_consumed", "sample_results.*fuel_consumed"),
        ("sample_id", "sample_results.*sample_id"),
        ("altitude_ft", "sample_results.*altitude_ft"),
        ("speed_kt", "sample_results.*speed_kt"),
    ],
)
def test_reference_metric_table_rejects_missing_required_sample_result_columns(
    missing_column,
    message,
):
    final_comparison, sample_results, reference_summary = make_reference_metric_inputs()

    with pytest.raises(ValueError, match=message):
        reference_comparison._build_reference_comparison_table(
            final_comparison,
            sample_results.drop(columns=[missing_column]),
            reference_summary,
        )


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


def test_reference_summary_produces_one_row_per_configured_sampling_method():
    summary = build_reference_summary(make_reference_config())

    assert list(summary.columns) == list(REFERENCE_SUMMARY_COLUMNS)
    assert summary["reference_sampling_method"].to_list() == ["lhs", "mc"]
    assert summary["reference_id"].to_list() == [
        "empirical_lhs_n12_seed3026",
        "empirical_mc_n12_seed3027",
    ]
    assert summary["n_ref"].to_list() == [12, 12]
    assert summary["reference_seed"].to_list() == [3026, 3027]


def test_reference_summary_preserves_empirical_labels_mode_ranges_and_effective_seed():
    config = make_reference_config(reference_sample_count=6, sampling_methods=("mc",))

    summary = build_reference_summary(config)
    row = summary.iloc[0]

    assert row["reference_id"] == "empirical_mc_n6_seed3027"
    assert row["reference_mode"] == "smoke"
    assert row["reference_kind"] == REFERENCE_KIND_EMPIRICAL_HIGH_SAMPLING_APPROXIMATION
    assert row["reference_sampling_method"] == "mc"
    assert row["n_ref"] == 6
    assert row["reference_seed"] == 3027
    assert row["altitude_min_ft"] == pytest.approx(DEFAULT_ALTITUDE_RANGE.lower)
    assert row["altitude_max_ft"] == pytest.approx(DEFAULT_ALTITUDE_RANGE.upper)
    assert row["speed_min_kt"] == pytest.approx(DEFAULT_SPEED_RANGE.lower)
    assert row["speed_max_kt"] == pytest.approx(DEFAULT_SPEED_RANGE.upper)
    label_text = " ".join(str(value) for value in row.to_dict().values())
    assert "ground_truth" not in label_text
    assert "true_optimum" not in label_text
    assert "validated_aircraft" not in label_text


def test_reference_summary_calculates_mean_minimum_and_best_point_from_executed_samples(
    monkeypatch,
):
    def fake_execute_reference_sampling_method(sampling_method, **_kwargs):
        return make_reference_evidence(sampling_method, fuels=(105.0, 95.0, 100.0))

    monkeypatch.setattr(
        reference_comparison,
        "_execute_reference_sampling_method",
        fake_execute_reference_sampling_method,
    )

    summary = build_reference_summary(make_reference_config(sampling_methods=("lhs",)))
    row = summary.iloc[0]

    assert row["reference_mean_fuel_consumed"] == pytest.approx(100.0)
    assert row["reference_min_fuel_consumed"] == pytest.approx(95.0)
    assert row["reference_best_sample_id"] == 2
    assert row["reference_best_altitude_ft"] == pytest.approx(24_000.0)
    assert row["reference_best_speed_kt"] == pytest.approx(450.0)


def test_reduced_smoke_reference_uses_reduced_n_ref_without_full_label(monkeypatch):
    def fake_execute_reference_sampling_method(sampling_method, **_kwargs):
        return make_reference_evidence(sampling_method, fuels=(105.0, 95.0, 100.0))

    monkeypatch.setattr(
        reference_comparison,
        "_execute_reference_sampling_method",
        fake_execute_reference_sampling_method,
    )

    summary = build_reference_summary(
        make_reference_config(reference_sample_count=3, sampling_methods=("lhs",))
    )
    row = summary.iloc[0]

    assert row["n_ref"] == 3
    assert row["reference_mode"] == "smoke"
    assert row["reference_id"] == "empirical_lhs_n3_seed3026"


@pytest.mark.parametrize(
    ("missing_column", "message"),
    [
        ("fuel_consumed", "sample_results.*fuel_consumed"),
        ("sample_id", "sample_results.*sample_id"),
        ("altitude_ft", "sample_results.*altitude_ft"),
        ("speed_kt", "sample_results.*speed_kt"),
    ],
)
def test_reference_summary_rejects_missing_required_sample_result_columns(
    missing_column,
    message,
    monkeypatch,
):
    def fake_execute_reference_sampling_method(sampling_method, **_kwargs):
        evidence = make_reference_evidence(sampling_method)
        return BatchExecutionEvidence(
            sample_results=evidence.sample_results.drop(columns=[missing_column]),
            batch_progress=evidence.batch_progress,
        )

    monkeypatch.setattr(
        reference_comparison,
        "_execute_reference_sampling_method",
        fake_execute_reference_sampling_method,
    )

    with pytest.raises(ValueError, match=message):
        build_reference_summary(make_reference_config(sampling_methods=("lhs",)))


def test_reference_summary_rejects_empty_reference_evidence(monkeypatch):
    def fake_execute_reference_sampling_method(_sampling_method, **_kwargs):
        evidence = make_reference_evidence("lhs")
        return BatchExecutionEvidence(
            sample_results=evidence.sample_results.iloc[0:0],
            batch_progress=evidence.batch_progress,
        )

    monkeypatch.setattr(
        reference_comparison,
        "_execute_reference_sampling_method",
        fake_execute_reference_sampling_method,
    )

    with pytest.raises(ValueError, match="sample_results must not be empty"):
        build_reference_summary(make_reference_config(sampling_methods=("lhs",)))


def test_real_reference_summary_generation_is_deterministic_for_same_config():
    config = make_reference_config(reference_sample_count=8, batch_size=4)

    first = build_reference_summary(config)
    second = build_reference_summary(config)

    pd.testing.assert_frame_equal(first, second)


def test_real_reference_summary_uses_matching_methods_and_configured_ranges():
    config = make_reference_config(reference_sample_count=8, batch_size=4)

    summary = build_reference_summary(config)

    assert summary["reference_sampling_method"].to_list() == ["lhs", "mc"]
    assert (
        summary["reference_best_altitude_ft"]
        .between(
            config.altitude_range.lower,
            config.altitude_range.upper,
        )
        .all()
    )
    assert (
        summary["reference_best_speed_kt"]
        .between(
            config.speed_range.lower,
            config.speed_range.upper,
        )
        .all()
    )
    assert summary["altitude_min_ft"].to_list() == pytest.approx([config.altitude_range.lower] * 2)
    assert summary["altitude_max_ft"].to_list() == pytest.approx([config.altitude_range.upper] * 2)
    assert summary["speed_min_kt"].to_list() == pytest.approx([config.speed_range.lower] * 2)
    assert summary["speed_max_kt"].to_list() == pytest.approx([config.speed_range.upper] * 2)


def test_reference_summary_library_path_writes_no_files(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    before_entries = set(os.listdir(tmp_path))

    summary = build_reference_summary(make_reference_config(reference_sample_count=6))

    after_entries = set(os.listdir(tmp_path))
    assert after_entries == before_entries == set()
    assert not (tmp_path / "outputs").exists()
    assert isinstance(summary, pd.DataFrame)


def test_reduced_reference_comparison_build_is_deterministic_and_returns_two_dataframes():
    config = make_reference_config(reference_sample_count=8, batch_size=4)

    first = build_reference_comparison(config)
    second = build_reference_comparison(config)

    assert isinstance(first.reference_summary, pd.DataFrame)
    assert isinstance(first.reference_comparison, pd.DataFrame)
    pd.testing.assert_frame_equal(first.reference_summary, second.reference_summary)
    pd.testing.assert_frame_equal(first.reference_comparison, second.reference_comparison)


def test_reference_comparison_joins_lhs_and_mc_rows_to_matching_references_only():
    result = build_reference_comparison(
        make_reference_config(reference_sample_count=8, batch_size=4)
    )
    comparison = result.reference_comparison

    assert set(comparison["sampling_method"]) == {"lhs", "mc"}
    assert (comparison["sampling_method"] == comparison["reference_sampling_method"]).all()
    assert (
        comparison.loc[comparison["sampling_method"] == "lhs", "reference_id"]
        .str.contains("empirical_lhs_")
        .all()
    )
    assert (
        comparison.loc[comparison["sampling_method"] == "mc", "reference_id"]
        .str.contains("empirical_mc_")
        .all()
    )


def test_reference_comparison_preserves_n_max_reached_context():
    config = make_reference_config(
        reference_sample_count=8,
        batch_size=4,
        relative_epsilon=0.000001,
    )

    comparison = build_reference_comparison(config).reference_comparison

    n_max_rows = comparison.loc[
        (comparison["final_state"] == FINAL_STATE_N_MAX_REACHED)
        | (comparison["stop_reason"] == STOP_REASON_N_MAX_REACHED)
    ]
    assert not n_max_rows.empty
    assert (n_max_rows["samples_used"] == n_max_rows["n_max"]).all()


def test_reference_comparison_library_api_is_quiet_file_free_and_cli_free(
    capsys,
    tmp_path,
    monkeypatch,
):
    monkeypatch.chdir(tmp_path)
    sys.modules.pop("sandbox_aero.cli", None)
    before_entries = set(os.listdir(tmp_path))

    result = build_reference_comparison(make_reference_config(reference_sample_count=6))
    captured = capsys.readouterr()

    after_entries = set(os.listdir(tmp_path))
    assert after_entries == before_entries == set()
    assert not (tmp_path / "outputs").exists()
    assert "sandbox_aero.cli" not in sys.modules
    assert captured.out == ""
    assert captured.err == ""
    assert isinstance(result.reference_summary, pd.DataFrame)
    assert isinstance(result.reference_comparison, pd.DataFrame)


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
        "build_reference_comparison",
        "build_reference_summary",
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
