"""Library-first stopping comparison history and final-table builders."""

from collections.abc import Iterable
from dataclasses import dataclass
from numbers import Real
from typing import Final

import pandas as pd

from sandbox_aero.experiments.batch_execution import (
    BatchExecutionConfig,
    BatchExecutionEvidence,
    execute_sampling_plan_in_batches,
)
from sandbox_aero.sampling import SamplingPlanConfig, generate_sampling_plan
from sandbox_aero.stopping.contracts import (
    DEFAULT_ASAPY_THRESHOLD,
    DEFAULT_CONFIDENCE_LEVEL,
    DEFAULT_K_CONFIRM,
    DEFAULT_N_MAX,
    DEFAULT_N_MIN,
    DEFAULT_RELATIVE_EPSILON,
    STOPPING_METHOD_ASAPY_RELATIVE_CHANGE,
    STOPPING_METHOD_CONFIRMED_FWCI,
    STOPPING_METHOD_FIXED_BUDGET,
    STOPPING_METHOD_NAIVE_FWCI,
    STOPPING_METHOD_ROLES,
    SUPPORTED_STOPPING_METHODS,
    StoppingConfig,
    StoppingMethod,
)
from sandbox_aero.stopping.criteria import evaluate_stopping_checkpoint
from sandbox_aero.stopping.statistics import CheckpointEvidence, calculate_checkpoint_evidence

EVALUATION_MODE_REPLAY: Final = "replay"
EVALUATION_MODE_OPERATIONAL_STOP: Final = "operational_stop"
SUPPORTED_EVALUATION_MODES: Final[frozenset[str]] = frozenset(
    {
        EVALUATION_MODE_REPLAY,
        EVALUATION_MODE_OPERATIONAL_STOP,
    }
)
DEFAULT_EVALUATION_MODES: Final = (
    EVALUATION_MODE_REPLAY,
    EVALUATION_MODE_OPERATIONAL_STOP,
)
DEFAULT_COMPARISON_SAMPLING_METHODS: Final = ("lhs", "mc")
DEFAULT_COMPARISON_STOPPING_METHODS: Final[tuple[StoppingMethod, ...]] = (
    STOPPING_METHOD_FIXED_BUDGET,
    STOPPING_METHOD_NAIVE_FWCI,
    STOPPING_METHOD_CONFIRMED_FWCI,
    STOPPING_METHOD_ASAPY_RELATIVE_CHANGE,
)
DEFAULT_COMPARISON_SEED: Final = 2026
DEFAULT_BATCH_SIZE: Final = 50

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
    "standard_deviation",
    "relative_standard_deviation_change",
)
FINAL_COMPARISON_COLUMNS: Final = (
    "sampling_method",
    "evaluation_mode",
    "stopping_method",
    "method_role",
    "final_state",
    "stop_reason",
    "samples_used",
    "batches_used",
    "final_mean_estimate",
    "ci_lower",
    "ci_upper",
    "ci_half_width",
    "relative_half_width",
    "relative_change",
    "standard_deviation",
    "relative_standard_deviation_change",
    "confirmation_count",
    "confidence_level",
    "relative_epsilon",
    "asapy_threshold",
    "n_min",
    "n_max",
    "k_confirm",
)
REFERENCE_COMPARISON_COLUMNS: Final = frozenset(
    {
        "reference_error",
        "n_ref",
        "cost_reduction",
        "best_region_distance",
    }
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


@dataclass(frozen=True)
class StoppingComparisonResult:
    """In-memory outputs for the stopping comparison API."""

    batch_history: pd.DataFrame
    final_comparison: pd.DataFrame


def build_stopping_comparison(
    *,
    sample_count: int = DEFAULT_N_MAX,
    batch_size: int = DEFAULT_BATCH_SIZE,
    seed: int = DEFAULT_COMPARISON_SEED,
    sampling_methods: Iterable[str] = DEFAULT_COMPARISON_SAMPLING_METHODS,
    stopping_configs: Iterable[StoppingConfig] | None = None,
    evaluation_modes: Iterable[str] = DEFAULT_EVALUATION_MODES,
    confidence_level: float = DEFAULT_CONFIDENCE_LEVEL,
    relative_epsilon: float = DEFAULT_RELATIVE_EPSILON,
    n_min: int = DEFAULT_N_MIN,
    k_confirm: int = DEFAULT_K_CONFIRM,
    asapy_threshold: float = DEFAULT_ASAPY_THRESHOLD,
    fixed_budget: int | None = None,
) -> StoppingComparisonResult:
    """Generate default sampling histories and return comparison DataFrames in memory."""
    sampling_method_values = tuple(sampling_methods)
    _validate_positive_integer("sample_count", sample_count)
    _validate_non_empty_values(sampling_method_values, field_name="sampling_methods")
    _validate_unique_values(sampling_method_values, field_name="sampling_methods")

    configs = (
        tuple(stopping_configs)
        if stopping_configs is not None
        else build_default_stopping_configs(
            confidence_level=confidence_level,
            relative_epsilon=relative_epsilon,
            n_min=n_min,
            n_max=sample_count,
            k_confirm=k_confirm,
            asapy_threshold=asapy_threshold,
            fixed_budget=fixed_budget,
        )
    )
    batch_history = _build_default_batch_history(
        sample_count=sample_count,
        batch_size=batch_size,
        seed=seed,
        sampling_methods=sampling_method_values,
        confidence_level=confidence_level,
    )
    final_comparison = build_final_comparison_table(
        batch_history,
        stopping_configs=configs,
        evaluation_modes=evaluation_modes,
    )
    return StoppingComparisonResult(
        batch_history=batch_history,
        final_comparison=final_comparison,
    )


def build_default_stopping_configs(
    *,
    confidence_level: float = DEFAULT_CONFIDENCE_LEVEL,
    relative_epsilon: float = DEFAULT_RELATIVE_EPSILON,
    n_min: int = DEFAULT_N_MIN,
    n_max: int = DEFAULT_N_MAX,
    k_confirm: int = DEFAULT_K_CONFIRM,
    asapy_threshold: float = DEFAULT_ASAPY_THRESHOLD,
    fixed_budget: int | None = None,
) -> tuple[StoppingConfig, ...]:
    """Build the four-method MVP stopping configuration set."""
    return tuple(
        StoppingConfig(
            method=method,
            confidence_level=confidence_level,
            relative_epsilon=relative_epsilon,
            n_min=n_min,
            n_max=n_max,
            k_confirm=k_confirm,
            asapy_threshold=asapy_threshold,
            fixed_budget=fixed_budget,
        )
        for method in DEFAULT_COMPARISON_STOPPING_METHODS
    )


def build_final_comparison_table(
    batch_history: pd.DataFrame,
    *,
    stopping_configs: Iterable[StoppingConfig] | None = None,
    evaluation_modes: Iterable[str] = DEFAULT_EVALUATION_MODES,
) -> pd.DataFrame:
    """Build final replay and operational-stop rows from accumulated batch history."""
    _validate_batch_history(batch_history)
    configs = (
        tuple(stopping_configs)
        if stopping_configs is not None
        else build_default_stopping_configs()
    )
    modes = tuple(evaluation_modes)
    _validate_stopping_configs(configs)
    _validate_evaluation_modes(modes)

    rows: list[dict[str, object]] = []
    for sampling_method in _ordered_unique_values(batch_history["sampling_method"]):
        method_history = _history_for_sampling_method(batch_history, sampling_method)
        for config in configs:
            _validate_history_covers_n_max(method_history, config, sampling_method=sampling_method)
            rows.extend(
                _build_final_rows_for_config(
                    method_history,
                    sampling_method=sampling_method,
                    config=config,
                    evaluation_modes=modes,
                )
            )

    return pd.DataFrame(rows, columns=FINAL_COMPARISON_COLUMNS)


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


def _build_default_batch_history(
    *,
    sample_count: int,
    batch_size: int,
    seed: int,
    sampling_methods: tuple[str, ...],
    confidence_level: float,
) -> pd.DataFrame:
    histories = [
        build_batch_history(
            _execute_sampling_method_history(
                sampling_method,
                sample_count=sample_count,
                batch_size=batch_size,
                seed=seed,
            ),
            confidence_level=confidence_level,
        )
        for sampling_method in sampling_methods
    ]
    return pd.concat(histories, ignore_index=True).loc[:, BATCH_HISTORY_COLUMNS]


def _execute_sampling_method_history(
    sampling_method: str,
    *,
    sample_count: int,
    batch_size: int,
    seed: int,
) -> BatchExecutionEvidence:
    plan = generate_sampling_plan(
        SamplingPlanConfig(
            sampling_method=sampling_method,
            sample_count=sample_count,
            seed=seed,
        )
    )
    return execute_sampling_plan_in_batches(plan, BatchExecutionConfig(batch_size=batch_size))


def _build_final_rows_for_config(
    method_history: pd.DataFrame,
    *,
    sampling_method: object,
    config: StoppingConfig,
    evaluation_modes: tuple[str, ...],
) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    if EVALUATION_MODE_REPLAY in evaluation_modes:
        rows.append(
            _build_replay_row(method_history, sampling_method=sampling_method, config=config)
        )
    if EVALUATION_MODE_OPERATIONAL_STOP in evaluation_modes:
        rows.append(
            _build_operational_stop_row(
                method_history, sampling_method=sampling_method, config=config
            )
        )
    return rows


def _build_replay_row(
    method_history: pd.DataFrame,
    *,
    sampling_method: object,
    config: StoppingConfig,
) -> dict[str, object]:
    eligible_history = _history_through_n_max(method_history, config)
    final_position = len(eligible_history) - 1
    decision, selected_row = _evaluate_replay_checkpoint(eligible_history, config)
    return _build_final_row(
        selected_row,
        sampling_method=sampling_method,
        evaluation_mode=EVALUATION_MODE_REPLAY,
        config=config,
        decision=decision,
        batches_used=final_position + 1,
    )


def _build_operational_stop_row(
    method_history: pd.DataFrame,
    *,
    sampling_method: object,
    config: StoppingConfig,
) -> dict[str, object]:
    confirmation_count = 0
    for position, (_, checkpoint_row) in enumerate(method_history.iterrows(), start=1):
        evidence = _checkpoint_evidence_from_row(checkpoint_row)
        decision = evaluate_stopping_checkpoint(
            config,
            evidence,
            prior_confirmation_count=confirmation_count,
        )
        confirmation_count = decision.confirmation_count
        if decision.should_stop:
            return _build_final_row(
                checkpoint_row,
                sampling_method=sampling_method,
                evaluation_mode=EVALUATION_MODE_OPERATIONAL_STOP,
                config=config,
                decision=decision,
                batches_used=position,
            )

    raise ValueError(f"batch_history did not produce a terminal decision for {config.method}")


def _evaluate_replay_checkpoint(method_history: pd.DataFrame, config: StoppingConfig):
    confirmation_count = 0
    selected_row = method_history.iloc[-1]
    selected_decision = None
    for _, checkpoint_row in method_history.iterrows():
        evidence = _checkpoint_evidence_from_row(checkpoint_row)
        decision = evaluate_stopping_checkpoint(
            config,
            evidence,
            prior_confirmation_count=confirmation_count,
        )
        confirmation_count = decision.confirmation_count
        selected_decision = decision
    if selected_decision is None or not selected_decision.should_stop:
        raise ValueError(f"replay history did not produce a terminal decision for {config.method}")
    return selected_decision, selected_row


def _build_final_row(
    checkpoint_row: pd.Series,
    *,
    sampling_method: object,
    evaluation_mode: str,
    config: StoppingConfig,
    decision,
    batches_used: int,
) -> dict[str, object]:
    return {
        "sampling_method": sampling_method,
        "evaluation_mode": evaluation_mode,
        "stopping_method": config.method,
        "method_role": STOPPING_METHOD_ROLES[config.method],
        "final_state": decision.final_state,
        "stop_reason": decision.stop_reason,
        "samples_used": _read_integer_count(
            checkpoint_row,
            "cumulative_sample_count",
            frame_name="batch_history",
        ),
        "batches_used": batches_used,
        "final_mean_estimate": _read_float(checkpoint_row, "mean_estimate"),
        "ci_lower": _read_optional_float(checkpoint_row, "ci_lower"),
        "ci_upper": _read_optional_float(checkpoint_row, "ci_upper"),
        "ci_half_width": _read_optional_float(checkpoint_row, "ci_half_width"),
        "relative_half_width": _read_optional_float(checkpoint_row, "relative_half_width"),
        "relative_change": _read_optional_float(checkpoint_row, "relative_change"),
        "standard_deviation": _read_optional_float(checkpoint_row, "standard_deviation"),
        "relative_standard_deviation_change": _read_optional_float(
            checkpoint_row,
            "relative_standard_deviation_change",
        ),
        "confirmation_count": decision.confirmation_count,
        "confidence_level": config.confidence_level,
        "relative_epsilon": config.relative_epsilon,
        "asapy_threshold": config.asapy_threshold,
        "n_min": config.n_min,
        "n_max": config.n_max,
        "k_confirm": config.k_confirm,
    }


def _checkpoint_evidence_from_row(row: pd.Series) -> CheckpointEvidence:
    return CheckpointEvidence(
        cumulative_sample_count=_read_integer_count(
            row,
            "cumulative_sample_count",
            frame_name="batch_history",
        ),
        mean_estimate=_read_float(row, "mean_estimate"),
        confidence_level=_read_float(row, "confidence_level"),
        ci_lower=_read_optional_float(row, "ci_lower"),
        ci_upper=_read_optional_float(row, "ci_upper"),
        ci_half_width=_read_optional_float(row, "ci_half_width"),
        relative_half_width=_read_optional_float(row, "relative_half_width"),
        relative_change=_read_optional_float(row, "relative_change"),
        standard_deviation=_read_optional_float(row, "standard_deviation"),
        relative_standard_deviation_change=_read_optional_float(
            row,
            "relative_standard_deviation_change",
        ),
    )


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
    previous_standard_deviation: float | None = None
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
            previous_standard_deviation=previous_standard_deviation,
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
                "standard_deviation": checkpoint_evidence.standard_deviation,
                "relative_standard_deviation_change": (
                    checkpoint_evidence.relative_standard_deviation_change
                ),
            }
        )
        previous_mean_estimate = checkpoint_evidence.mean_estimate
        previous_standard_deviation = checkpoint_evidence.standard_deviation

    return rows


def _history_for_sampling_method(
    batch_history: pd.DataFrame, sampling_method: object
) -> pd.DataFrame:
    method_history = batch_history.loc[batch_history["sampling_method"] == sampling_method]
    return method_history.sort_values("batch_id", kind="stable").reset_index(drop=True)


def _history_through_n_max(method_history: pd.DataFrame, config: StoppingConfig) -> pd.DataFrame:
    terminal_positions = method_history.index[
        method_history["cumulative_sample_count"] >= config.n_max
    ].to_list()
    return method_history.loc[: terminal_positions[0]]


def _progress_for_sampling_method(
    batch_progress: pd.DataFrame,
    sampling_method: object,
) -> pd.DataFrame:
    if "sampling_method" not in batch_progress.columns:
        return batch_progress
    return batch_progress.loc[batch_progress["sampling_method"] == sampling_method]


def _validate_batch_history(batch_history: pd.DataFrame) -> None:
    _validate_required_columns(batch_history, BATCH_HISTORY_COLUMNS, frame_name="batch_history")
    if batch_history.empty:
        raise ValueError("batch_history must not be empty")
    for sampling_method in _ordered_unique_values(batch_history["sampling_method"]):
        method_history = _history_for_sampling_method(batch_history, sampling_method)
        _validate_progress_checkpoints(method_history)
        _validate_cumulative_counts(method_history, sampling_method=sampling_method)


def _validate_stopping_configs(configs: tuple[StoppingConfig, ...]) -> None:
    if not configs:
        raise ValueError("stopping_configs must not be empty")
    methods = tuple(config.method for config in configs)
    _validate_unique_values(methods, field_name="stopping_configs.method")
    unsupported_methods = [method for method in methods if method not in SUPPORTED_STOPPING_METHODS]
    if unsupported_methods:
        unsupported_text = ", ".join(unsupported_methods)
        raise ValueError(f"stopping_configs include unsupported methods: {unsupported_text}")


def _validate_evaluation_modes(evaluation_modes: tuple[str, ...]) -> None:
    if not evaluation_modes:
        raise ValueError("evaluation_modes must not be empty")
    _validate_unique_values(evaluation_modes, field_name="evaluation_modes")
    unsupported_modes = [
        mode for mode in evaluation_modes if mode not in SUPPORTED_EVALUATION_MODES
    ]
    if unsupported_modes:
        unsupported_text = ", ".join(unsupported_modes)
        raise ValueError(f"evaluation_modes include unsupported values: {unsupported_text}")


def _validate_history_covers_n_max(
    method_history: pd.DataFrame,
    config: StoppingConfig,
    *,
    sampling_method: object,
) -> None:
    max_sample_count = int(method_history["cumulative_sample_count"].max())
    if max_sample_count < config.n_max:
        raise ValueError(
            "batch_history must include a completed n_max checkpoint "
            f"for sampling_method={sampling_method!r}, stopping_method={config.method!r}"
        )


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


def _validate_cumulative_counts(method_history: pd.DataFrame, *, sampling_method: object) -> None:
    previous_count = 0
    for _, row in method_history.iterrows():
        cumulative_count = _read_integer_count(
            row,
            "cumulative_sample_count",
            frame_name="batch_history",
        )
        if cumulative_count <= previous_count:
            raise ValueError(
                "batch_history cumulative_sample_count must increase for "
                f"sampling_method={sampling_method!r}"
            )
        previous_count = cumulative_count


def _read_integer_count(row: pd.Series, column: str, *, frame_name: str) -> int:
    value = row[column]
    if isinstance(value, bool) or not isinstance(value, Real):
        raise ValueError(f"{frame_name}.{column} must be an integer")
    if pd.isna(value) or int(value) != value:
        raise ValueError(f"{frame_name}.{column} must be an integer")
    if value < 0:
        raise ValueError(f"{frame_name}.{column} must be non-negative")
    return int(value)


def _read_float(row: pd.Series, column: str) -> float:
    value = row[column]
    if isinstance(value, bool) or not isinstance(value, Real) or pd.isna(value):
        raise ValueError(f"batch_history.{column} must be a number")
    return float(value)


def _read_optional_float(row: pd.Series, column: str) -> float | None:
    value = row[column]
    if value is None or pd.isna(value):
        return None
    if isinstance(value, bool) or not isinstance(value, Real):
        raise ValueError(f"batch_history.{column} must be a number when available")
    return float(value)


def _validate_positive_integer(name: str, value: int) -> None:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} must be an integer")
    if value <= 0:
        raise ValueError(f"{name} must be positive")


def _validate_non_empty_values(values: tuple[object, ...], *, field_name: str) -> None:
    if not values:
        raise ValueError(f"{field_name} must not be empty")


def _validate_unique_values(values: tuple[object, ...], *, field_name: str) -> None:
    if len(set(values)) != len(values):
        raise ValueError(f"{field_name} must not contain duplicate values")


def _ordered_unique_values(values: pd.Series) -> list[object]:
    return list(dict.fromkeys(values.to_list()))


__all__ = (
    "BATCH_HISTORY_COLUMNS",
    "DEFAULT_BATCH_SIZE",
    "DEFAULT_COMPARISON_SAMPLING_METHODS",
    "DEFAULT_COMPARISON_SEED",
    "DEFAULT_COMPARISON_STOPPING_METHODS",
    "DEFAULT_EVALUATION_MODES",
    "EVALUATION_MODE_OPERATIONAL_STOP",
    "EVALUATION_MODE_REPLAY",
    "FINAL_COMPARISON_COLUMNS",
    "REFERENCE_COMPARISON_COLUMNS",
    "REQUIRED_BATCH_PROGRESS_COLUMNS",
    "REQUIRED_SAMPLE_RESULT_COLUMNS",
    "SUPPORTED_EVALUATION_MODES",
    "StoppingComparisonResult",
    "build_batch_history",
    "build_default_stopping_configs",
    "build_final_comparison_table",
    "build_stopping_comparison",
)
