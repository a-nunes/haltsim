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
    build_batch_history,
)
from sandbox_aero.sampling import SamplingPlanConfig, generate_sampling_plan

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
