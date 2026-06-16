"""Library-first stopping comparison history builders."""

from numbers import Real
from typing import Final

import pandas as pd

from sandbox_aero.experiments.batch_execution import BatchExecutionEvidence
from sandbox_aero.stopping.contracts import DEFAULT_CONFIDENCE_LEVEL
from sandbox_aero.stopping.statistics import calculate_checkpoint_evidence

BATCH_HISTORY_COLUMNS: Final = (
    "sampling_method",
    "batch_id",
    "cumulative_sample_count",
    "batch_sample_count",
    "mean_estimate",
    "confidence_level",
    "ci_lower",
    "ci_upper",
    "ci_half_width",
    "relative_half_width",
    "relative_change",
)
REQUIRED_SAMPLE_RESULT_COLUMNS: Final = (
    "sampling_method",
    "batch_id",
    "fuel_consumed",
)
REQUIRED_BATCH_PROGRESS_COLUMNS: Final = (
    "batch_id",
    "executed_sample_count",
    "cumulative_executed_sample_count",
)


def build_batch_history(
    evidence: BatchExecutionEvidence,
    *,
    confidence_level: float = DEFAULT_CONFIDENCE_LEVEL,
) -> pd.DataFrame:
    """Derive accumulated checkpoint history from batch execution evidence."""
    _validate_required_columns(
        evidence.sample_results,
        REQUIRED_SAMPLE_RESULT_COLUMNS,
        frame_name="sample_results",
    )
    _validate_required_columns(
        evidence.batch_progress,
        REQUIRED_BATCH_PROGRESS_COLUMNS,
        frame_name="batch_progress",
    )
    if evidence.sample_results.empty:
        raise ValueError("sample_results must not be empty")
    if evidence.batch_progress.empty:
        raise ValueError("batch_progress must not be empty")

    rows: list[dict[str, object]] = []
    for sampling_method in _ordered_unique_values(evidence.sample_results["sampling_method"]):
        rows.extend(
            _build_method_history_rows(
                evidence.sample_results,
                evidence.batch_progress,
                sampling_method=sampling_method,
                confidence_level=confidence_level,
            )
        )

    return pd.DataFrame(rows, columns=BATCH_HISTORY_COLUMNS)


def _build_method_history_rows(
    sample_results: pd.DataFrame,
    batch_progress: pd.DataFrame,
    *,
    sampling_method: object,
    confidence_level: float,
) -> list[dict[str, object]]:
    method_samples = sample_results.loc[sample_results["sampling_method"] == sampling_method]
    method_progress = _progress_for_sampling_method(batch_progress, sampling_method)
    _validate_progress_checkpoints(method_progress)
    _validate_samples_have_progress(method_samples, method_progress, sampling_method)

    rows: list[dict[str, object]] = []
    previous_mean_estimate: float | None = None
    accumulated_batch_ids: list[object] = []

    for _, progress_row in method_progress.sort_values("batch_id", kind="stable").iterrows():
        batch_id = progress_row["batch_id"]
        accumulated_batch_ids.append(batch_id)

        batch_samples = method_samples.loc[method_samples["batch_id"] == batch_id, "fuel_consumed"]
        accumulated_samples = method_samples.loc[
            method_samples["batch_id"].isin(accumulated_batch_ids),
            "fuel_consumed",
        ]
        batch_sample_count = _read_integer_count(
            progress_row,
            "executed_sample_count",
            frame_name="batch_progress",
        )
        cumulative_sample_count = _read_integer_count(
            progress_row,
            "cumulative_executed_sample_count",
            frame_name="batch_progress",
        )
        _validate_checkpoint_counts(
            batch_id=batch_id,
            sampling_method=sampling_method,
            batch_sample_count=batch_sample_count,
            cumulative_sample_count=cumulative_sample_count,
            actual_batch_sample_count=len(batch_samples),
            actual_cumulative_sample_count=len(accumulated_samples),
        )

        checkpoint_evidence = calculate_checkpoint_evidence(
            accumulated_samples,
            confidence_level=confidence_level,
            previous_mean_estimate=previous_mean_estimate,
        )
        if checkpoint_evidence.cumulative_sample_count != cumulative_sample_count:
            raise ValueError(
                "checkpoint cumulative sample count must match batch_progress "
                f"for sampling_method={sampling_method!r}, batch_id={batch_id!r}"
            )

        rows.append(
            {
                "sampling_method": sampling_method,
                "batch_id": batch_id,
                "cumulative_sample_count": cumulative_sample_count,
                "batch_sample_count": batch_sample_count,
                "mean_estimate": checkpoint_evidence.mean_estimate,
                "confidence_level": checkpoint_evidence.confidence_level,
                "ci_lower": checkpoint_evidence.ci_lower,
                "ci_upper": checkpoint_evidence.ci_upper,
                "ci_half_width": checkpoint_evidence.ci_half_width,
                "relative_half_width": checkpoint_evidence.relative_half_width,
                "relative_change": checkpoint_evidence.relative_change,
            }
        )
        previous_mean_estimate = checkpoint_evidence.mean_estimate

    return rows


def _progress_for_sampling_method(
    batch_progress: pd.DataFrame,
    sampling_method: object,
) -> pd.DataFrame:
    if "sampling_method" not in batch_progress.columns:
        return batch_progress
    return batch_progress.loc[batch_progress["sampling_method"] == sampling_method]


def _validate_required_columns(
    frame: pd.DataFrame,
    required_columns: tuple[str, ...],
    *,
    frame_name: str,
) -> None:
    missing_columns = [column for column in required_columns if column not in frame.columns]
    if missing_columns:
        missing_columns_text = ", ".join(missing_columns)
        raise ValueError(f"{frame_name} missing required columns: {missing_columns_text}")


def _validate_progress_checkpoints(batch_progress: pd.DataFrame) -> None:
    if batch_progress.empty:
        raise ValueError("batch_progress must include checkpoints for each sampling method")
    if batch_progress["batch_id"].duplicated().any():
        raise ValueError("batch_progress must contain one row per batch checkpoint")


def _validate_samples_have_progress(
    sample_results: pd.DataFrame,
    batch_progress: pd.DataFrame,
    sampling_method: object,
) -> None:
    progress_batch_ids = set(batch_progress["batch_id"].to_list())
    sample_batch_ids = set(sample_results["batch_id"].to_list())
    missing_batch_ids = sample_batch_ids - progress_batch_ids
    if missing_batch_ids:
        missing_text = ", ".join(str(batch_id) for batch_id in sorted(missing_batch_ids))
        raise ValueError(
            "batch_progress missing checkpoints for "
            f"sampling_method={sampling_method!r}, batch_id: {missing_text}"
        )


def _validate_checkpoint_counts(
    *,
    batch_id: object,
    sampling_method: object,
    batch_sample_count: int,
    cumulative_sample_count: int,
    actual_batch_sample_count: int,
    actual_cumulative_sample_count: int,
) -> None:
    if batch_sample_count != actual_batch_sample_count:
        raise ValueError(
            "batch sample count must match sample_results "
            f"for sampling_method={sampling_method!r}, batch_id={batch_id!r}"
        )
    if cumulative_sample_count != actual_cumulative_sample_count:
        raise ValueError(
            "cumulative sample count must match accumulated sample_results "
            f"for sampling_method={sampling_method!r}, batch_id={batch_id!r}"
        )


def _read_integer_count(row: pd.Series, column: str, *, frame_name: str) -> int:
    value = row[column]
    if isinstance(value, bool) or not isinstance(value, Real):
        raise ValueError(f"{frame_name}.{column} must be an integer")
    if pd.isna(value) or int(value) != value:
        raise ValueError(f"{frame_name}.{column} must be an integer")
    if value < 0:
        raise ValueError(f"{frame_name}.{column} must be non-negative")
    return int(value)


def _ordered_unique_values(values: pd.Series) -> list[object]:
    return list(dict.fromkeys(values.to_list()))


__all__ = (
    "BATCH_HISTORY_COLUMNS",
    "REQUIRED_BATCH_PROGRESS_COLUMNS",
    "REQUIRED_SAMPLE_RESULT_COLUMNS",
    "build_batch_history",
)
