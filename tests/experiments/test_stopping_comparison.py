import os

import pandas as pd
import pytest

from sandbox_aero.experiments.batch_execution import (
    BatchExecutionConfig,
    BatchExecutionEvidence,
    execute_sampling_plan_in_batches,
)
from sandbox_aero.experiments.stopping_comparison import (
    BATCH_HISTORY_COLUMNS,
    EVALUATION_MODE_OPERATIONAL_STOP,
    EVALUATION_MODE_REPLAY,
    FINAL_COMPARISON_COLUMNS,
    REFERENCE_COMPARISON_COLUMNS,
    build_batch_history,
    build_default_stopping_configs,
    build_final_comparison_table,
    build_stopping_comparison,
)
from sandbox_aero.sampling import SamplingPlanConfig, generate_sampling_plan
from sandbox_aero.stopping.contracts import (
    FINAL_STATE_N_MAX_REACHED,
    METHOD_ROLE_BASELINE,
    METHOD_ROLE_HEURISTIC_BASELINE,
    METHOD_ROLE_RECOMMENDED_INITIAL_OPERATIONAL_CRITERION,
    STOP_REASON_N_MAX_REACHED,
    STOPPING_METHOD_ASAPY_RELATIVE_CHANGE,
    STOPPING_METHOD_CONFIRMED_FWCI,
    STOPPING_METHOD_FIXED_BUDGET,
    STOPPING_METHOD_NAIVE_FWCI,
    STOPPING_METHOD_ROLES,
    StoppingConfig,
)

POLLUTION_COLUMNS = {
    "stopping_method",
    "final_state",
    "stop_reason",
    "reference_error",
    "n_ref",
    "cost_reduction",
    "best_region_distance",
}
STOPPING_OR_CONVERGENCE_COLUMNS = {
    "relative_half_width",
    "relative_change",
    "confirmation_count",
    "stop_reason",
    "final_state",
}
NON_GOAL_REFERENCE_COLUMNS = {
    "reference_error",
    "n_ref",
    "cost_reduction",
    "best_region_distance",
}
ALL_STOPPING_METHODS = {
    STOPPING_METHOD_FIXED_BUDGET,
    STOPPING_METHOD_NAIVE_FWCI,
    STOPPING_METHOD_CONFIRMED_FWCI,
    STOPPING_METHOD_ASAPY_RELATIVE_CHANGE,
}
EXPECTED_METHOD_ROLES = {
    STOPPING_METHOD_FIXED_BUDGET: METHOD_ROLE_BASELINE,
    STOPPING_METHOD_NAIVE_FWCI: METHOD_ROLE_BASELINE,
    STOPPING_METHOD_CONFIRMED_FWCI: METHOD_ROLE_RECOMMENDED_INITIAL_OPERATIONAL_CRITERION,
    STOPPING_METHOD_ASAPY_RELATIVE_CHANGE: METHOD_ROLE_HEURISTIC_BASELINE,
}


def make_synthetic_evidence() -> BatchExecutionEvidence:
    return BatchExecutionEvidence(
        sample_results=pd.DataFrame(
            {
                "sampling_method": ["lhs", "lhs", "lhs"],
                "batch_id": [1, 1, 2],
                "sample_id": [1, 2, 3],
                "fuel_consumed": [100.0, 102.0, 104.0],
            }
        ),
        batch_progress=pd.DataFrame(
            {
                "batch_id": [1, 2],
                "executed_sample_count": [2, 1],
                "cumulative_executed_sample_count": [2, 3],
            }
        ),
    )


def make_multi_method_evidence() -> BatchExecutionEvidence:
    return BatchExecutionEvidence(
        sample_results=pd.DataFrame(
            {
                "sampling_method": ["lhs", "lhs", "mc", "mc"],
                "batch_id": [1, 2, 1, 2],
                "fuel_consumed": [100.0, 104.0, 200.0, 210.0],
            }
        ),
        batch_progress=pd.DataFrame(
            {
                "sampling_method": ["lhs", "lhs", "mc", "mc"],
                "batch_id": [1, 2, 1, 2],
                "executed_sample_count": [1, 1, 1, 1],
                "cumulative_executed_sample_count": [1, 2, 1, 2],
            }
        ),
    )


def make_comparison_history() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "sampling_method": "lhs",
                "batch_id": 1,
                "cumulative_sample_count": 1,
                "batch_sample_count": 1,
                "mean_estimate": 100.0,
                "confidence_level": 0.95,
                "ci_lower": None,
                "ci_upper": None,
                "ci_half_width": None,
                "relative_half_width": None,
                "relative_change": None,
            },
            {
                "sampling_method": "lhs",
                "batch_id": 2,
                "cumulative_sample_count": 2,
                "batch_sample_count": 1,
                "mean_estimate": 101.0,
                "confidence_level": 0.95,
                "ci_lower": 98.0,
                "ci_upper": 104.0,
                "ci_half_width": 3.0,
                "relative_half_width": 0.03,
                "relative_change": 0.03,
            },
            {
                "sampling_method": "lhs",
                "batch_id": 3,
                "cumulative_sample_count": 3,
                "batch_sample_count": 1,
                "mean_estimate": 101.5,
                "confidence_level": 0.95,
                "ci_lower": 100.0,
                "ci_upper": 103.0,
                "ci_half_width": 1.5,
                "relative_half_width": 0.015,
                "relative_change": 0.025,
            },
            {
                "sampling_method": "lhs",
                "batch_id": 4,
                "cumulative_sample_count": 4,
                "batch_sample_count": 1,
                "mean_estimate": 102.0,
                "confidence_level": 0.95,
                "ci_lower": 101.0,
                "ci_upper": 103.0,
                "ci_half_width": 1.0,
                "relative_half_width": 0.01,
                "relative_change": 0.015,
            },
        ],
        columns=BATCH_HISTORY_COLUMNS,
    )


def make_comparison_configs() -> tuple[StoppingConfig, ...]:
    return build_default_stopping_configs(
        n_min=2,
        n_max=4,
        k_confirm=2,
        fixed_budget=3,
        relative_epsilon=0.02,
        asapy_threshold=0.02,
    )


def test_synthetic_evidence_with_two_batches_produces_two_history_rows():
    history = build_batch_history(make_synthetic_evidence())

    assert len(history) == 2
    assert history["sampling_method"].to_list() == ["lhs", "lhs"]
    assert history["batch_id"].to_list() == [1, 2]


def test_history_table_uses_stable_techspec_column_order():
    history = build_batch_history(make_synthetic_evidence())

    assert list(history.columns) == list(BATCH_HISTORY_COLUMNS)


def test_mean_estimate_uses_all_accumulated_fuel_samples_through_each_checkpoint():
    history = build_batch_history(make_synthetic_evidence())

    assert history["mean_estimate"].to_list() == pytest.approx([101.0, 102.0])
    assert history["ci_half_width"].iloc[0] == pytest.approx(12.706204736174694)
    assert history["relative_change"].iloc[1] == pytest.approx(1.0 / 101.0)


def test_history_preserves_full_and_partial_batch_counts_from_progress_evidence():
    history = build_batch_history(make_synthetic_evidence())

    assert history["batch_sample_count"].to_list() == [2, 1]
    assert history["cumulative_sample_count"].to_list() == [2, 3]


def test_history_keeps_one_row_per_method_and_checkpoint_with_method_progress():
    history = build_batch_history(make_multi_method_evidence())

    assert history["sampling_method"].to_list() == ["lhs", "lhs", "mc", "mc"]
    assert history["batch_id"].to_list() == [1, 2, 1, 2]
    assert history["cumulative_sample_count"].to_list() == [1, 2, 1, 2]
    assert history["mean_estimate"].to_list() == pytest.approx([100.0, 102.0, 200.0, 205.0])


@pytest.mark.parametrize(
    ("frame_name", "missing_column", "message"),
    [
        ("sample_results", "fuel_consumed", "sample_results.*fuel_consumed"),
        ("sample_results", "batch_id", "sample_results.*batch_id"),
        (
            "batch_progress",
            "cumulative_executed_sample_count",
            "batch_progress.*cumulative_executed_sample_count",
        ),
    ],
)
def test_missing_required_evidence_columns_raise_descriptive_value_errors(
    frame_name,
    missing_column,
    message,
):
    evidence = make_synthetic_evidence()
    frame_without_column = getattr(evidence, frame_name).drop(columns=[missing_column])
    broken_evidence = BatchExecutionEvidence(
        sample_results=frame_without_column
        if frame_name == "sample_results"
        else evidence.sample_results,
        batch_progress=frame_without_column
        if frame_name == "batch_progress"
        else evidence.batch_progress,
    )

    with pytest.raises(ValueError, match=message):
        build_batch_history(broken_evidence)


def test_base_history_table_excludes_stopping_final_and_reference_reporting_fields():
    history = build_batch_history(make_synthetic_evidence())

    assert POLLUTION_COLUMNS.isdisjoint(history.columns)


def test_batch_execution_evidence_remains_decoupled_from_stopping_history_fields():
    evidence = make_synthetic_evidence()

    assert STOPPING_OR_CONVERGENCE_COLUMNS.isdisjoint(evidence.sample_results.columns)
    assert STOPPING_OR_CONVERGENCE_COLUMNS.isdisjoint(evidence.batch_progress.columns)

    history = build_batch_history(evidence)

    assert {"relative_half_width", "relative_change"}.issubset(history.columns)


@pytest.mark.parametrize("sampling_method", ["lhs", "mc"])
def test_real_batch_execution_evidence_derives_history_without_writing_files(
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

    history = build_batch_history(evidence)

    after_entries = set(os.listdir(tmp_path))
    assert after_entries == before_entries == set()
    assert list(history.columns) == list(BATCH_HISTORY_COLUMNS)
    assert history["sampling_method"].to_list() == [sampling_method] * 3
    assert history["batch_id"].to_list() == [1, 2, 3]
    assert history["batch_sample_count"].to_list() == [2, 2, 1]
    assert history["cumulative_sample_count"].to_list() == [2, 4, 5]
    assert history["mean_estimate"].iloc[-1] == pytest.approx(
        evidence.sample_results["fuel_consumed"].mean()
    )


def test_final_comparison_table_uses_stable_techspec_column_order():
    final_table = build_final_comparison_table(
        make_comparison_history(),
        stopping_configs=make_comparison_configs(),
    )

    assert list(final_table.columns) == list(FINAL_COMPARISON_COLUMNS)


def test_method_role_labels_appear_for_all_four_methods():
    final_table = build_final_comparison_table(
        make_comparison_history(),
        stopping_configs=make_comparison_configs(),
        evaluation_modes=(EVALUATION_MODE_OPERATIONAL_STOP,),
    )

    observed_roles = final_table.set_index("stopping_method")["method_role"].to_dict()

    assert observed_roles == EXPECTED_METHOD_ROLES
    assert observed_roles == dict(STOPPING_METHOD_ROLES)


def test_n_max_reached_rows_preserve_explicit_state_and_stop_reason():
    config = StoppingConfig(
        method=STOPPING_METHOD_NAIVE_FWCI,
        n_min=2,
        n_max=4,
        relative_epsilon=0.001,
    )

    final_table = build_final_comparison_table(
        make_comparison_history(),
        stopping_configs=(config,),
        evaluation_modes=(EVALUATION_MODE_OPERATIONAL_STOP,),
    )

    assert final_table.loc[0, "final_state"] == FINAL_STATE_N_MAX_REACHED
    assert final_table.loc[0, "stop_reason"] == STOP_REASON_N_MAX_REACHED
    assert final_table.loc[0, "samples_used"] == 4


def test_operational_stop_rows_choose_first_eligible_checkpoint_for_each_criterion():
    final_table = build_final_comparison_table(
        make_comparison_history(),
        stopping_configs=make_comparison_configs(),
        evaluation_modes=(EVALUATION_MODE_OPERATIONAL_STOP,),
    ).set_index("stopping_method")

    assert final_table.loc[STOPPING_METHOD_FIXED_BUDGET, "samples_used"] == 3
    assert final_table.loc[STOPPING_METHOD_NAIVE_FWCI, "samples_used"] == 3
    assert final_table.loc[STOPPING_METHOD_CONFIRMED_FWCI, "samples_used"] == 4
    assert final_table.loc[STOPPING_METHOD_ASAPY_RELATIVE_CHANGE, "samples_used"] == 4


def test_replay_rows_evaluate_over_same_completed_history_for_sampling_method():
    final_table = build_final_comparison_table(
        make_comparison_history(),
        stopping_configs=make_comparison_configs(),
        evaluation_modes=(EVALUATION_MODE_REPLAY,),
    )

    assert set(final_table["stopping_method"]) == ALL_STOPPING_METHODS
    assert final_table["samples_used"].to_list() == [4, 4, 4, 4]
    assert final_table["batches_used"].to_list() == [4, 4, 4, 4]
    assert final_table["final_mean_estimate"].to_list() == pytest.approx([102.0] * 4)


def test_default_comparison_includes_lhs_and_mc_four_methods_and_two_modes():
    result = build_stopping_comparison(sample_count=6, batch_size=3, seed=2026, n_min=3)
    final_table = result.final_comparison

    assert set(final_table["sampling_method"]) == {"lhs", "mc"}
    assert set(final_table["stopping_method"]) == ALL_STOPPING_METHODS
    assert set(final_table["evaluation_mode"]) == {
        EVALUATION_MODE_REPLAY,
        EVALUATION_MODE_OPERATIONAL_STOP,
    }
    assert len(final_table) == 2 * 4 * 2


def test_default_comparison_is_deterministic_for_fixed_seed_and_small_campaign():
    first = build_stopping_comparison(sample_count=6, batch_size=3, seed=2026, n_min=3)
    second = build_stopping_comparison(sample_count=6, batch_size=3, seed=2026, n_min=3)

    pd.testing.assert_frame_equal(first.batch_history, second.batch_history)
    pd.testing.assert_frame_equal(first.final_comparison, second.final_comparison)


def test_final_comparison_table_excludes_reference_based_non_goal_columns():
    result = build_stopping_comparison(sample_count=6, batch_size=3, seed=2026, n_min=3)

    assert REFERENCE_COMPARISON_COLUMNS == NON_GOAL_REFERENCE_COLUMNS
    assert NON_GOAL_REFERENCE_COLUMNS.isdisjoint(result.final_comparison.columns)
    assert NON_GOAL_REFERENCE_COLUMNS.isdisjoint(result.batch_history.columns)


def test_library_api_returns_dataframes_without_writing_files(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    before_entries = set(os.listdir(tmp_path))

    result = build_stopping_comparison(sample_count=6, batch_size=3, seed=2026, n_min=3)

    after_entries = set(os.listdir(tmp_path))
    assert after_entries == before_entries == set()
    assert not (tmp_path / "outputs").exists()
    assert isinstance(result.batch_history, pd.DataFrame)
    assert isinstance(result.final_comparison, pd.DataFrame)
