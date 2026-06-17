"""Contracts and builders for empirical reference comparison experiments."""

from collections.abc import Iterable
from dataclasses import dataclass, field
from math import isfinite, sqrt
from numbers import Real
from typing import Final

import pandas as pd

from sandbox_aero.experiments.batch_execution import (
    BatchExecutionConfig,
    BatchExecutionEvidence,
    execute_sampling_plan_in_batches,
)
from sandbox_aero.experiments.stopping_comparison import (
    DEFAULT_BATCH_SIZE,
    DEFAULT_COMPARISON_SAMPLING_METHODS,
    DEFAULT_COMPARISON_SEED,
    DEFAULT_EVALUATION_MODES,
    FINAL_COMPARISON_COLUMNS,
    build_batch_history,
    build_default_stopping_configs,
    build_final_comparison_table,
)
from sandbox_aero.sampling.plans import (
    DEFAULT_ALTITUDE_RANGE,
    DEFAULT_SPEED_RANGE,
    SUPPORTED_SAMPLING_METHODS,
    SamplingPlanConfig,
    SamplingRange,
    generate_sampling_plan,
)
from sandbox_aero.stopping.contracts import (
    DEFAULT_ASAPY_THRESHOLD,
    DEFAULT_CONFIDENCE_LEVEL,
    DEFAULT_K_CONFIRM,
    DEFAULT_N_MAX,
    DEFAULT_N_MIN,
    DEFAULT_RELATIVE_EPSILON,
    StoppingConfig,
)

DEFAULT_N_REF: Final = 5_000
DEFAULT_REFERENCE_SEED: Final = 3026
DEFAULT_REFERENCE_MODE: Final = "full"
REFERENCE_MODE_FULL: Final = "full"
REFERENCE_MODE_SMOKE: Final = "smoke"
REFERENCE_MODE_DEVELOPMENT: Final = "development"
SUPPORTED_REFERENCE_MODES: Final[frozenset[str]] = frozenset(
    {
        REFERENCE_MODE_FULL,
        REFERENCE_MODE_SMOKE,
        REFERENCE_MODE_DEVELOPMENT,
    }
)
REFERENCE_KIND_EMPIRICAL_HIGH_SAMPLING_APPROXIMATION: Final = (
    "empirical_high_sampling_approximation"
)

REFERENCE_SUMMARY_COLUMNS: Final = (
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
_REFERENCE_COMPARISON_APPEND_COLUMNS: Final = (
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
REFERENCE_COMPARISON_COLUMNS: Final = (
    FINAL_COMPARISON_COLUMNS + _REFERENCE_COMPARISON_APPEND_COLUMNS
)
_REQUIRED_REFERENCE_SAMPLE_RESULT_COLUMNS: Final = (
    "sampling_method",
    "sample_id",
    "altitude_ft",
    "speed_kt",
    "fuel_consumed",
)
_REQUIRED_REFERENCE_COMPARISON_SAMPLE_RESULT_COLUMNS: Final = (
    "sampling_method",
    "sample_id",
    "altitude_ft",
    "speed_kt",
    "fuel_consumed",
)
_REQUIRED_REFERENCE_SUMMARY_COMPARISON_COLUMNS: Final = (
    "reference_id",
    "reference_mode",
    "reference_kind",
    "reference_sampling_method",
    "n_ref",
    "altitude_min_ft",
    "altitude_max_ft",
    "speed_min_kt",
    "speed_max_kt",
    "reference_mean_fuel_consumed",
    "reference_min_fuel_consumed",
    "reference_best_altitude_ft",
    "reference_best_speed_kt",
)
_REFERENCE_SEED_OFFSETS: Final = {
    "lhs": 0,
    "mc": 1,
}


@dataclass(frozen=True)
class ReferenceComparisonConfig:
    """Configuration boundary for empirical reference comparison runs."""

    sample_count: int = DEFAULT_N_MAX
    batch_size: int = DEFAULT_BATCH_SIZE
    campaign_seed: int = DEFAULT_COMPARISON_SEED
    reference_sample_count: int = DEFAULT_N_REF
    reference_seed: int = DEFAULT_REFERENCE_SEED
    reference_mode: str = DEFAULT_REFERENCE_MODE
    sampling_methods: Iterable[str] = DEFAULT_COMPARISON_SAMPLING_METHODS
    confidence_level: float = DEFAULT_CONFIDENCE_LEVEL
    relative_epsilon: float = DEFAULT_RELATIVE_EPSILON
    n_min: int = DEFAULT_N_MIN
    k_confirm: int = DEFAULT_K_CONFIRM
    asapy_threshold: float = DEFAULT_ASAPY_THRESHOLD
    fixed_budget: int | None = None
    altitude_range: SamplingRange = field(default=DEFAULT_ALTITUDE_RANGE)
    speed_range: SamplingRange = field(default=DEFAULT_SPEED_RANGE)

    def __post_init__(self) -> None:
        """Validate sampling, reference, and stopping-compatible parameters."""
        _validate_positive_integer("sample_count", self.sample_count)
        _validate_positive_integer("batch_size", self.batch_size)
        _validate_positive_integer("campaign_seed", self.campaign_seed)
        _validate_positive_integer("reference_sample_count", self.reference_sample_count)
        _validate_positive_integer("reference_seed", self.reference_seed)
        _validate_reference_mode(self.reference_mode, self.reference_sample_count)
        method_values = _sampling_methods_as_tuple(self.sampling_methods)
        _validate_sampling_methods(method_values)
        object.__setattr__(self, "sampling_methods", method_values)

        _validate_probability("confidence_level", self.confidence_level)
        _validate_positive_finite_number("relative_epsilon", self.relative_epsilon)
        _validate_positive_integer("n_min", self.n_min)
        _validate_positive_integer("k_confirm", self.k_confirm)
        _validate_positive_finite_number("asapy_threshold", self.asapy_threshold)
        if self.n_min > self.sample_count:
            raise ValueError("n_min must be less than or equal to sample_count")

        if self.fixed_budget is not None:
            _validate_positive_integer("fixed_budget", self.fixed_budget)
            if self.fixed_budget > self.sample_count:
                raise ValueError("fixed_budget must be less than or equal to sample_count")

        if not isinstance(self.altitude_range, SamplingRange):
            raise ValueError("altitude_range must be a SamplingRange")
        if not isinstance(self.speed_range, SamplingRange):
            raise ValueError("speed_range must be a SamplingRange")


@dataclass(frozen=True)
class ReferenceComparisonResult:
    """In-memory tabular outputs for empirical reference comparison."""

    reference_summary: pd.DataFrame
    reference_comparison: pd.DataFrame

    def __post_init__(self) -> None:
        """Validate result table contracts without mutating or writing artifacts."""
        if not isinstance(self.reference_summary, pd.DataFrame):
            raise ValueError("reference_summary must be a pandas DataFrame")
        if not isinstance(self.reference_comparison, pd.DataFrame):
            raise ValueError("reference_comparison must be a pandas DataFrame")


def build_reference_comparison(
    config: ReferenceComparisonConfig,
    *,
    stopping_configs: Iterable[StoppingConfig] | None = None,
    evaluation_modes: Iterable[str] = DEFAULT_EVALUATION_MODES,
) -> ReferenceComparisonResult:
    """Build stopped-campaign rows enriched with empirical reference metrics."""
    if not isinstance(config, ReferenceComparisonConfig):
        raise ValueError("config must be a ReferenceComparisonConfig")

    campaign_sample_results, batch_history = _build_campaign_tables(config)
    configs = (
        tuple(stopping_configs)
        if stopping_configs is not None
        else build_default_stopping_configs(
            confidence_level=config.confidence_level,
            relative_epsilon=config.relative_epsilon,
            n_min=config.n_min,
            n_max=config.sample_count,
            k_confirm=config.k_confirm,
            asapy_threshold=config.asapy_threshold,
            fixed_budget=config.fixed_budget,
        )
    )
    final_comparison = build_final_comparison_table(
        batch_history,
        stopping_configs=configs,
        evaluation_modes=evaluation_modes,
    )
    reference_summary = build_reference_summary(config)
    reference_comparison = _build_reference_comparison_table(
        final_comparison,
        campaign_sample_results,
        reference_summary,
    )
    return ReferenceComparisonResult(
        reference_summary=reference_summary,
        reference_comparison=reference_comparison,
    )


def build_reference_summary(config: ReferenceComparisonConfig) -> pd.DataFrame:
    """Generate one empirical reference summary row for each sampling method."""
    if not isinstance(config, ReferenceComparisonConfig):
        raise ValueError("config must be a ReferenceComparisonConfig")

    rows = [
        _build_reference_summary_row(config, sampling_method=sampling_method)
        for sampling_method in config.sampling_methods
    ]
    return pd.DataFrame(rows, columns=REFERENCE_SUMMARY_COLUMNS)


def _build_campaign_tables(config: ReferenceComparisonConfig) -> tuple[pd.DataFrame, pd.DataFrame]:
    sample_results_frames: list[pd.DataFrame] = []
    batch_history_frames: list[pd.DataFrame] = []
    for sampling_method in config.sampling_methods:
        evidence = _execute_campaign_sampling_method(
            sampling_method,
            sample_count=config.sample_count,
            batch_size=config.batch_size,
            seed=config.campaign_seed,
            altitude_range=config.altitude_range,
            speed_range=config.speed_range,
        )
        sample_results_frames.append(evidence.sample_results)
        batch_history_frames.append(
            build_batch_history(evidence, confidence_level=config.confidence_level)
        )

    return (
        pd.concat(sample_results_frames, ignore_index=True),
        pd.concat(batch_history_frames, ignore_index=True),
    )


def _execute_campaign_sampling_method(
    sampling_method: str,
    *,
    sample_count: int,
    batch_size: int,
    seed: int,
    altitude_range: SamplingRange,
    speed_range: SamplingRange,
) -> BatchExecutionEvidence:
    plan = generate_sampling_plan(
        SamplingPlanConfig(
            sampling_method=sampling_method,
            sample_count=sample_count,
            seed=seed,
            altitude_range=altitude_range,
            speed_range=speed_range,
        )
    )
    return execute_sampling_plan_in_batches(plan, BatchExecutionConfig(batch_size=batch_size))


def _build_reference_comparison_table(
    final_comparison: pd.DataFrame,
    campaign_sample_results: pd.DataFrame,
    reference_summary: pd.DataFrame,
) -> pd.DataFrame:
    _validate_final_comparison(final_comparison)
    _validate_campaign_sample_results(campaign_sample_results)
    _validate_reference_summary_for_comparison(reference_summary)

    rows = []
    for _, final_row in final_comparison.iterrows():
        reference_row = _matching_reference_row(reference_summary, final_row["sampling_method"])
        comparison_row = {column: final_row[column] for column in FINAL_COMPARISON_COLUMNS}
        comparison_row.update(
            _build_reference_metric_values(
                final_row,
                campaign_sample_results,
                reference_row,
            )
        )
        rows.append(comparison_row)

    return pd.DataFrame(rows, columns=REFERENCE_COMPARISON_COLUMNS)


def _build_reference_metric_values(
    final_row: pd.Series,
    campaign_sample_results: pd.DataFrame,
    reference_row: pd.Series,
) -> dict[str, object]:
    sampling_method = final_row["sampling_method"]
    samples_used = _read_positive_integer(
        final_row,
        "samples_used",
        frame_name="final_comparison",
    )
    campaign_mean = _read_float(
        final_row,
        "final_mean_estimate",
        frame_name="final_comparison",
    )
    campaign_best_row = _campaign_best_sample_through_count(
        campaign_sample_results,
        sampling_method=sampling_method,
        samples_used=samples_used,
    )

    campaign_min = _read_float(campaign_best_row, "fuel_consumed", frame_name="sample_results")
    reference_mean = _read_float(
        reference_row,
        "reference_mean_fuel_consumed",
        frame_name="reference_summary",
    )
    reference_min = _read_float(
        reference_row,
        "reference_min_fuel_consumed",
        frame_name="reference_summary",
    )
    n_ref = _read_positive_integer(reference_row, "n_ref", frame_name="reference_summary")
    reference_error = campaign_mean - reference_mean
    minimum_fuel_error = campaign_min - reference_min

    return {
        **_reference_identity_values(reference_row, n_ref=n_ref),
        "campaign_mean_fuel_consumed": campaign_mean,
        "reference_mean_fuel_consumed": reference_mean,
        "reference_error": reference_error,
        "reference_absolute_error": abs(reference_error),
        "campaign_min_fuel_consumed": campaign_min,
        "reference_min_fuel_consumed": reference_min,
        "minimum_fuel_error": minimum_fuel_error,
        "minimum_fuel_absolute_error": abs(minimum_fuel_error),
        **_campaign_best_point_values(campaign_best_row),
        **_reference_best_point_values(reference_row),
        "best_region_distance": _calculate_best_region_distance(
            campaign_best_row,
            reference_row,
        ),
        "cost_reduction": 1.0 - (samples_used / n_ref),
    }


def _reference_identity_values(reference_row: pd.Series, *, n_ref: int) -> dict[str, object]:
    return {
        "reference_id": reference_row["reference_id"],
        "reference_mode": reference_row["reference_mode"],
        "reference_kind": reference_row["reference_kind"],
        "reference_sampling_method": reference_row["reference_sampling_method"],
        "n_ref": n_ref,
    }


def _campaign_best_point_values(campaign_best_row: pd.Series) -> dict[str, float]:
    return {
        "campaign_best_altitude_ft": _read_float(
            campaign_best_row,
            "altitude_ft",
            frame_name="sample_results",
        ),
        "campaign_best_speed_kt": _read_float(
            campaign_best_row,
            "speed_kt",
            frame_name="sample_results",
        ),
    }


def _reference_best_point_values(reference_row: pd.Series) -> dict[str, float]:
    return {
        "reference_best_altitude_ft": _read_float(
            reference_row,
            "reference_best_altitude_ft",
            frame_name="reference_summary",
        ),
        "reference_best_speed_kt": _read_float(
            reference_row,
            "reference_best_speed_kt",
            frame_name="reference_summary",
        ),
    }


def _campaign_best_sample_through_count(
    sample_results: pd.DataFrame,
    *,
    sampling_method: object,
    samples_used: int,
) -> pd.Series:
    method_samples = sample_results.loc[
        sample_results["sampling_method"] == sampling_method
    ].sort_values("sample_id", kind="stable")
    selected_samples = method_samples.head(samples_used)
    if len(selected_samples) < samples_used:
        raise ValueError(
            "sample_results must include at least samples_used rows for "
            f"sampling_method={sampling_method!r}"
        )

    fuel_values = _numeric_series(
        selected_samples,
        "fuel_consumed",
        frame_name="sample_results",
    )
    return selected_samples.loc[fuel_values.idxmin()]


def _calculate_best_region_distance(
    campaign_best_row: pd.Series,
    reference_row: pd.Series,
) -> float:
    altitude_width = _range_width(
        reference_row,
        lower_column="altitude_min_ft",
        upper_column="altitude_max_ft",
    )
    speed_width = _range_width(
        reference_row,
        lower_column="speed_min_kt",
        upper_column="speed_max_kt",
    )
    normalized_altitude_delta = (
        _read_float(campaign_best_row, "altitude_ft", frame_name="sample_results")
        - _read_float(
            reference_row,
            "reference_best_altitude_ft",
            frame_name="reference_summary",
        )
    ) / altitude_width
    normalized_speed_delta = (
        _read_float(campaign_best_row, "speed_kt", frame_name="sample_results")
        - _read_float(
            reference_row,
            "reference_best_speed_kt",
            frame_name="reference_summary",
        )
    ) / speed_width
    return sqrt(normalized_altitude_delta**2 + normalized_speed_delta**2)


def _range_width(
    row: pd.Series,
    *,
    lower_column: str,
    upper_column: str,
) -> float:
    lower = _read_float(row, lower_column, frame_name="reference_summary")
    upper = _read_float(row, upper_column, frame_name="reference_summary")
    width = upper - lower
    if width <= 0:
        raise ValueError(
            f"reference_summary range width must be positive for {lower_column}/{upper_column}"
        )
    return width


def _matching_reference_row(reference_summary: pd.DataFrame, sampling_method: object) -> pd.Series:
    matching_rows = reference_summary.loc[
        reference_summary["reference_sampling_method"] == sampling_method
    ]
    if matching_rows.empty:
        raise ValueError(
            "No matching reference row for "
            f"sampling_method={sampling_method!r}; expected reference_sampling_method to match"
        )
    if len(matching_rows) > 1:
        raise ValueError(
            "reference_summary must contain exactly one matching row for "
            f"sampling_method={sampling_method!r}"
        )
    return matching_rows.iloc[0]


def _build_reference_summary_row(
    config: ReferenceComparisonConfig,
    *,
    sampling_method: str,
) -> dict[str, object]:
    reference_seed = _reference_seed_for_method(config.reference_seed, sampling_method)
    evidence = _execute_reference_sampling_method(
        sampling_method,
        sample_count=config.reference_sample_count,
        batch_size=config.batch_size,
        seed=reference_seed,
        altitude_range=config.altitude_range,
        speed_range=config.speed_range,
    )
    return _summarize_reference_evidence(
        evidence,
        config=config,
        sampling_method=sampling_method,
        reference_seed=reference_seed,
    )


def _execute_reference_sampling_method(
    sampling_method: str,
    *,
    sample_count: int,
    batch_size: int,
    seed: int,
    altitude_range: SamplingRange,
    speed_range: SamplingRange,
) -> BatchExecutionEvidence:
    plan = generate_sampling_plan(
        SamplingPlanConfig(
            sampling_method=sampling_method,
            sample_count=sample_count,
            seed=seed,
            altitude_range=altitude_range,
            speed_range=speed_range,
        )
    )
    return execute_sampling_plan_in_batches(plan, BatchExecutionConfig(batch_size=batch_size))


def _summarize_reference_evidence(
    evidence: BatchExecutionEvidence,
    *,
    config: ReferenceComparisonConfig,
    sampling_method: str,
    reference_seed: int,
) -> dict[str, object]:
    sample_results = evidence.sample_results
    _validate_reference_sample_results(sample_results, sampling_method=sampling_method)
    method_results = sample_results.loc[sample_results["sampling_method"] == sampling_method].copy()
    fuel_values = _numeric_series(
        method_results,
        "fuel_consumed",
        frame_name="sample_results",
    )
    best_index = fuel_values.idxmin()
    best_row = method_results.loc[best_index]

    return {
        "reference_id": _reference_id(
            sampling_method=sampling_method,
            n_ref=len(method_results),
            reference_seed=reference_seed,
        ),
        "reference_mode": config.reference_mode,
        "reference_kind": REFERENCE_KIND_EMPIRICAL_HIGH_SAMPLING_APPROXIMATION,
        "reference_sampling_method": sampling_method,
        "n_ref": len(method_results),
        "reference_seed": reference_seed,
        "altitude_min_ft": float(config.altitude_range.lower),
        "altitude_max_ft": float(config.altitude_range.upper),
        "speed_min_kt": float(config.speed_range.lower),
        "speed_max_kt": float(config.speed_range.upper),
        "reference_mean_fuel_consumed": float(fuel_values.mean()),
        "reference_min_fuel_consumed": float(fuel_values.min()),
        "reference_best_sample_id": _sample_id_value(best_row["sample_id"]),
        "reference_best_altitude_ft": float(best_row["altitude_ft"]),
        "reference_best_speed_kt": float(best_row["speed_kt"]),
    }


def _reference_seed_for_method(reference_seed: int, sampling_method: str) -> int:
    if sampling_method not in _REFERENCE_SEED_OFFSETS:
        supported_methods = ", ".join(sorted(_REFERENCE_SEED_OFFSETS))
        raise ValueError(f"reference sampling method must be one of: {supported_methods}")
    return reference_seed + _REFERENCE_SEED_OFFSETS[sampling_method]


def _reference_id(*, sampling_method: str, n_ref: int, reference_seed: int) -> str:
    return f"empirical_{sampling_method}_n{n_ref}_seed{reference_seed}"


def _validate_final_comparison(final_comparison: pd.DataFrame) -> None:
    _validate_required_columns(
        final_comparison,
        FINAL_COMPARISON_COLUMNS,
        frame_name="final_comparison",
    )
    if final_comparison.empty:
        raise ValueError("final_comparison must not be empty")


def _validate_campaign_sample_results(sample_results: pd.DataFrame) -> None:
    _validate_required_columns(
        sample_results,
        _REQUIRED_REFERENCE_COMPARISON_SAMPLE_RESULT_COLUMNS,
        frame_name="sample_results",
        context="reference comparison",
    )
    if sample_results.empty:
        raise ValueError("sample_results must not be empty")


def _validate_reference_summary_for_comparison(reference_summary: pd.DataFrame) -> None:
    _validate_required_columns(
        reference_summary,
        _REQUIRED_REFERENCE_SUMMARY_COMPARISON_COLUMNS,
        frame_name="reference_summary",
    )
    if reference_summary.empty:
        raise ValueError("reference_summary must not be empty")


def _validate_reference_sample_results(
    sample_results: pd.DataFrame,
    *,
    sampling_method: str,
) -> None:
    missing_columns = [
        column
        for column in _REQUIRED_REFERENCE_SAMPLE_RESULT_COLUMNS
        if column not in sample_results.columns
    ]
    if missing_columns:
        missing_columns_text = ", ".join(missing_columns)
        raise ValueError(
            f"sample_results missing required reference columns: {missing_columns_text}"
        )
    if sample_results.empty:
        raise ValueError("sample_results must not be empty")

    method_results = sample_results.loc[sample_results["sampling_method"] == sampling_method]
    if method_results.empty:
        raise ValueError(
            f"sample_results must include rows for reference_sampling_method={sampling_method!r}"
        )


def _validate_required_columns(
    frame: pd.DataFrame,
    required_columns: tuple[str, ...],
    *,
    frame_name: str,
    context: str | None = None,
) -> None:
    missing_columns = [column for column in required_columns if column not in frame.columns]
    if not missing_columns:
        return

    missing_columns_text = ", ".join(missing_columns)
    if context is None:
        raise ValueError(f"{frame_name} missing required columns: {missing_columns_text}")
    raise ValueError(f"{frame_name} missing required {context} columns: {missing_columns_text}")


def _numeric_series(
    frame: pd.DataFrame,
    column: str,
    *,
    frame_name: str,
) -> pd.Series:
    try:
        values = pd.to_numeric(frame[column], errors="raise")
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{frame_name}.{column} must be numeric") from exc
    if values.isna().any():
        raise ValueError(f"{frame_name}.{column} must not contain missing values")
    return values.astype(float)


def _read_float(row: pd.Series, column: str, *, frame_name: str) -> float:
    value = row[column]
    if isinstance(value, bool) or not isinstance(value, Real) or pd.isna(value):
        raise ValueError(f"{frame_name}.{column} must be a number")
    return float(value)


def _read_positive_integer(row: pd.Series, column: str, *, frame_name: str) -> int:
    value = row[column]
    if isinstance(value, bool) or not isinstance(value, Real) or pd.isna(value):
        raise ValueError(f"{frame_name}.{column} must be an integer")
    if int(value) != value:
        raise ValueError(f"{frame_name}.{column} must be an integer")
    if value <= 0:
        raise ValueError(f"{frame_name}.{column} must be positive")
    return int(value)


def _sample_id_value(value: object) -> object:
    if isinstance(value, float) and value.is_integer():
        return int(value)
    return value


def _validate_reference_mode(reference_mode: str, reference_sample_count: int) -> None:
    if not isinstance(reference_mode, str):
        raise ValueError("reference_mode must be a string")
    if reference_mode not in SUPPORTED_REFERENCE_MODES:
        supported_modes = ", ".join(sorted(SUPPORTED_REFERENCE_MODES))
        raise ValueError(f"reference_mode must be one of: {supported_modes}")
    if reference_mode == REFERENCE_MODE_FULL and reference_sample_count < DEFAULT_N_REF:
        raise ValueError(
            "reference_mode='full' requires reference_sample_count greater than or equal "
            f"to {DEFAULT_N_REF}"
        )


def _validate_sampling_methods(sampling_methods: Iterable[str]) -> None:
    method_values = _sampling_methods_as_tuple(sampling_methods)
    if not method_values:
        raise ValueError("sampling_methods must not be empty")
    if len(set(method_values)) != len(method_values):
        raise ValueError("sampling_methods must not contain duplicate values")
    unsupported_methods = [
        method for method in method_values if method not in SUPPORTED_SAMPLING_METHODS
    ]
    if unsupported_methods:
        supported_methods = ", ".join(sorted(SUPPORTED_SAMPLING_METHODS))
        unsupported_text = ", ".join(str(method) for method in unsupported_methods)
        raise ValueError(
            "sampling_methods include unsupported values: "
            f"{unsupported_text}. Supported values: {supported_methods}"
        )


def _sampling_methods_as_tuple(sampling_methods: Iterable[str]) -> tuple[str, ...]:
    if isinstance(sampling_methods, str):
        return (sampling_methods,)
    try:
        return tuple(sampling_methods)
    except TypeError as exc:
        raise ValueError("sampling_methods must be an iterable of method labels") from exc


def _validate_positive_integer(name: str, value: int) -> None:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} must be an integer")
    if value <= 0:
        raise ValueError(f"{name} must be positive")


def _validate_positive_finite_number(name: str, value: float) -> None:
    if isinstance(value, bool) or not isinstance(value, int | float):
        raise ValueError(f"{name} must be a number")
    if not isfinite(float(value)):
        raise ValueError(f"{name} must be finite")
    if value <= 0:
        raise ValueError(f"{name} must be positive")


def _validate_probability(name: str, value: float) -> None:
    if isinstance(value, bool) or not isinstance(value, int | float):
        raise ValueError(f"{name} must be a number")
    if not isfinite(float(value)):
        raise ValueError(f"{name} must be finite")
    if value <= 0 or value >= 1:
        raise ValueError(f"{name} must be between 0 and 1")


__all__ = (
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
