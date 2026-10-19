import os
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

import sandbox_aero.experiments.batch_execution as batch_execution
from sandbox_aero.experiments.batch_execution import (
    BATCH_PROGRESS_COLUMNS,
    SAMPLE_RESULT_COLUMNS,
    SAMPLE_RESULT_CORE_COLUMNS,
    SAMPLE_RESULT_DIAGNOSTIC_COLUMNS,
    BatchExecutionConfig,
    BatchExecutionEvidence,
    execute_sampling_plan_in_batches,
)
from sandbox_aero.sampling import SamplingPlanConfig, generate_sampling_plan

REQUIRED_PLAN_COLUMNS = [
    "sampling_method",
    "sample_id",
    "altitude_ft",
    "speed_kt",
    "seed",
]
EXPECTED_SAMPLE_RESULT_CORE_COLUMNS = [
    "sampling_method",
    "batch_id",
    "sample_id",
    "seed",
    "altitude_ft",
    "speed_kt",
    "fuel_consumed",
    "time_of_flight",
]
EXPECTED_SAMPLE_RESULT_DIAGNOSTIC_COLUMNS = [
    "wind_component_kt",
    "noise_factor",
    "base_fuel_consumed",
    "ground_speed_kt",
    "lift_drag_ratio",
]
EXPECTED_SAMPLE_RESULT_COLUMNS = (
    EXPECTED_SAMPLE_RESULT_CORE_COLUMNS + EXPECTED_SAMPLE_RESULT_DIAGNOSTIC_COLUMNS
)
EXPECTED_BATCH_PROGRESS_COLUMNS = [
    "batch_id",
    "planned_sample_count",
    "executed_sample_count",
    "cumulative_executed_sample_count",
    "status",
]
STOPPING_OR_CONVERGENCE_COLUMNS = {
    "fwci",
    "confidence_interval",
    "relative_half_width",
    "relative_change",
    "confirmation_count",
    "stop_reason",
    "reference_error",
    "n_max_reached",
}


def make_valid_plan() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "sampling_method": ["lhs", "lhs", "lhs", "lhs", "lhs"],
            "sample_id": [10, 20, 30, 40, 50],
            "altitude_ft": [12_000.0, 18_000.0, 24_000.0, 30_000.0, 34_000.0],
            "speed_kt": [380.0, 420.0, 450.0, 480.0, 520.0],
            "seed": [101, 102, 103, 104, 105],
        },
        columns=REQUIRED_PLAN_COLUMNS,
    )


@pytest.mark.parametrize("batch_size", [0, -1])
def test_batch_execution_config_rejects_non_positive_batch_size(batch_size):
    with pytest.raises(ValueError, match="batch_size"):
        BatchExecutionConfig(batch_size=batch_size)


@pytest.mark.parametrize("batch_size", [1.5, "2", None])
def test_batch_execution_config_rejects_non_integer_batch_size(batch_size):
    with pytest.raises(ValueError, match="integer"):
        BatchExecutionConfig(batch_size=batch_size)


def test_batch_execution_config_rejects_boolean_batch_size():
    with pytest.raises(ValueError, match="batch_size"):
        BatchExecutionConfig(batch_size=True)


def test_execute_sampling_plan_rejects_empty_plan_before_scenario_execution(monkeypatch):
    def fail_if_scenario_runs(*_args, **_kwargs):
        raise AssertionError("scenario must not run for an empty sampling plan")

    monkeypatch.setattr(batch_execution, "run_route_scenario", fail_if_scenario_runs)
    empty_plan = pd.DataFrame(columns=REQUIRED_PLAN_COLUMNS)

    with pytest.raises(ValueError, match="sampling_plan must not be empty"):
        execute_sampling_plan_in_batches(empty_plan, BatchExecutionConfig(batch_size=2))


@pytest.mark.parametrize("missing_column", REQUIRED_PLAN_COLUMNS)
def test_execute_sampling_plan_rejects_missing_required_columns_before_scenario_execution(
    missing_column,
    monkeypatch,
):
    def fail_if_scenario_runs(*_args, **_kwargs):
        raise AssertionError("scenario must not run when required plan columns are missing")

    monkeypatch.setattr(batch_execution, "run_route_scenario", fail_if_scenario_runs)
    plan = make_valid_plan().drop(columns=[missing_column])

    with pytest.raises(ValueError, match=f"sampling_plan.*{missing_column}"):
        execute_sampling_plan_in_batches(plan, BatchExecutionConfig(batch_size=2))


def test_execute_sampling_plan_propagates_invalid_scenario_values():
    plan = make_valid_plan()
    plan.loc[0, "altitude_ft"] = 0.0

    with pytest.raises(ValueError, match="altitude_ft"):
        execute_sampling_plan_in_batches(plan, BatchExecutionConfig(batch_size=2))


def test_execute_sampling_plan_returns_evidence_with_ordered_schemas():
    plan = make_valid_plan()
    plan["future_input_metadata"] = "ignored-by-current-slice"

    evidence = execute_sampling_plan_in_batches(
        plan,
        BatchExecutionConfig(batch_size=2),
    )

    assert isinstance(evidence, BatchExecutionEvidence)
    assert list(SAMPLE_RESULT_CORE_COLUMNS) == EXPECTED_SAMPLE_RESULT_CORE_COLUMNS
    assert list(SAMPLE_RESULT_DIAGNOSTIC_COLUMNS) == EXPECTED_SAMPLE_RESULT_DIAGNOSTIC_COLUMNS
    assert list(SAMPLE_RESULT_COLUMNS) == EXPECTED_SAMPLE_RESULT_COLUMNS
    assert list(BATCH_PROGRESS_COLUMNS) == EXPECTED_BATCH_PROGRESS_COLUMNS
    assert list(evidence.sample_results.columns) == EXPECTED_SAMPLE_RESULT_COLUMNS
    assert list(evidence.batch_progress.columns) == EXPECTED_BATCH_PROGRESS_COLUMNS


def test_valid_execution_returns_one_sample_result_row_per_plan_row():
    plan = make_valid_plan()

    evidence = execute_sampling_plan_in_batches(plan, BatchExecutionConfig(batch_size=2))

    assert len(evidence.sample_results) == len(plan)


def test_execute_sampling_plan_supports_full_batches_and_final_partial_batch():
    evidence = execute_sampling_plan_in_batches(
        make_valid_plan(),
        BatchExecutionConfig(batch_size=2),
    )

    assert evidence.sample_results["batch_id"].to_list() == [1, 1, 2, 2, 3]
    assert evidence.batch_progress["batch_id"].to_list() == [1, 2, 3]
    assert evidence.batch_progress["planned_sample_count"].to_list() == [2, 2, 1]
    assert evidence.batch_progress["executed_sample_count"].to_list() == [2, 2, 1]
    assert evidence.batch_progress["cumulative_executed_sample_count"].to_list() == [2, 4, 5]
    assert evidence.batch_progress["status"].to_list() == ["completed", "completed", "completed"]


def test_sample_results_preserve_plan_identity_and_inputs():
    plan = make_valid_plan()

    evidence = execute_sampling_plan_in_batches(plan, BatchExecutionConfig(batch_size=2))

    pd.testing.assert_series_equal(
        evidence.sample_results["sampling_method"],
        plan["sampling_method"],
        check_names=False,
    )
    pd.testing.assert_series_equal(
        evidence.sample_results["sample_id"],
        plan["sample_id"],
        check_names=False,
    )
    pd.testing.assert_series_equal(evidence.sample_results["seed"], plan["seed"], check_names=False)
    pd.testing.assert_series_equal(
        evidence.sample_results["altitude_ft"],
        plan["altitude_ft"],
        check_names=False,
    )
    pd.testing.assert_series_equal(
        evidence.sample_results["speed_kt"],
        plan["speed_kt"],
        check_names=False,
    )


def test_sample_results_include_route_scenario_outputs_with_prd_time_of_flight_column():
    evidence = execute_sampling_plan_in_batches(
        make_valid_plan(),
        BatchExecutionConfig(batch_size=2),
    )

    assert (evidence.sample_results["fuel_consumed"] > 0).all()
    assert (evidence.sample_results["time_of_flight"] > 0).all()
    assert "time_of_flight_hours" not in evidence.sample_results.columns


def test_sample_result_diagnostics_are_finite_and_appended_after_core_columns():
    evidence = execute_sampling_plan_in_batches(
        make_valid_plan(),
        BatchExecutionConfig(batch_size=2),
    )

    assert list(evidence.sample_results.columns[: len(EXPECTED_SAMPLE_RESULT_CORE_COLUMNS)]) == (
        EXPECTED_SAMPLE_RESULT_CORE_COLUMNS
    )
    assert list(evidence.sample_results.columns[len(EXPECTED_SAMPLE_RESULT_CORE_COLUMNS) :]) == (
        EXPECTED_SAMPLE_RESULT_DIAGNOSTIC_COLUMNS
    )
    diagnostic_values = evidence.sample_results[EXPECTED_SAMPLE_RESULT_DIAGNOSTIC_COLUMNS]
    assert np.isfinite(diagnostic_values).all().all()
    assert (evidence.sample_results["noise_factor"] > 0).all()
    assert (evidence.sample_results["base_fuel_consumed"] > 0).all()
    assert (evidence.sample_results["ground_speed_kt"] > 0).all()
    assert (evidence.sample_results["lift_drag_ratio"] > 0).all()


def test_sample_result_diagnostics_are_mapped_from_scenario_result(monkeypatch):
    scenario_result = SimpleNamespace(
        fuel_consumed=123.0,
        time_of_flight_hours=0.5,
        wind_component_kt=-12.5,
        noise_factor=1.03,
        base_fuel_consumed=120.0,
        ground_speed_kt=420.0,
        lift_drag_ratio=15.5,
    )

    monkeypatch.setattr(
        batch_execution,
        "run_route_scenario",
        lambda _scenario_input: scenario_result,
    )

    evidence = execute_sampling_plan_in_batches(
        make_valid_plan().head(1),
        BatchExecutionConfig(batch_size=1),
    )
    row = evidence.sample_results.iloc[0]

    assert row["fuel_consumed"] == scenario_result.fuel_consumed
    assert row["time_of_flight"] == scenario_result.time_of_flight_hours
    assert row["wind_component_kt"] == scenario_result.wind_component_kt
    assert row["noise_factor"] == scenario_result.noise_factor
    assert row["base_fuel_consumed"] == scenario_result.base_fuel_consumed
    assert row["ground_speed_kt"] == scenario_result.ground_speed_kt
    assert row["lift_drag_ratio"] == scenario_result.lift_drag_ratio


def test_repeated_execution_is_deterministic_for_same_plan_and_config():
    plan = make_valid_plan()
    config = BatchExecutionConfig(batch_size=2)

    first_evidence = execute_sampling_plan_in_batches(plan, config)
    second_evidence = execute_sampling_plan_in_batches(plan, config)

    pd.testing.assert_frame_equal(first_evidence.sample_results, second_evidence.sample_results)
    pd.testing.assert_frame_equal(first_evidence.batch_progress, second_evidence.batch_progress)


def test_batch_evidence_excludes_stopping_and_convergence_columns():
    evidence = execute_sampling_plan_in_batches(
        make_valid_plan(),
        BatchExecutionConfig(batch_size=2),
    )

    assert STOPPING_OR_CONVERGENCE_COLUMNS.isdisjoint(evidence.sample_results.columns)
    assert STOPPING_OR_CONVERGENCE_COLUMNS.isdisjoint(evidence.batch_progress.columns)


@pytest.mark.parametrize("sampling_method", ["lhs", "mc"])
def test_real_sampling_plan_execution_returns_one_row_per_plan_row_without_writing_files(
    sampling_method,
    tmp_path,
    monkeypatch,
):
    monkeypatch.chdir(tmp_path)
    before_entries = set(os.listdir(tmp_path))
    plan = generate_sampling_plan(
        SamplingPlanConfig(sampling_method=sampling_method, sample_count=5, seed=2026)
    )

    evidence = execute_sampling_plan_in_batches(plan, BatchExecutionConfig(batch_size=2))

    after_entries = set(os.listdir(tmp_path))
    assert len(evidence.sample_results) == len(plan)
    assert evidence.sample_results["sampling_method"].to_list() == [sampling_method] * len(plan)
    assert evidence.batch_progress["cumulative_executed_sample_count"].iloc[-1] == len(plan)
    assert after_entries == before_entries == set()
