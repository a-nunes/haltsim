"""Contracts for empirical reference comparison experiments."""

from collections.abc import Iterable
from dataclasses import dataclass, field
from math import isfinite
from typing import Final

import pandas as pd

from sandbox_aero.experiments.stopping_comparison import (
    DEFAULT_BATCH_SIZE,
    DEFAULT_COMPARISON_SAMPLING_METHODS,
    DEFAULT_COMPARISON_SEED,
    FINAL_COMPARISON_COLUMNS,
)
from sandbox_aero.sampling.plans import (
    DEFAULT_ALTITUDE_RANGE,
    DEFAULT_SPEED_RANGE,
    SUPPORTED_SAMPLING_METHODS,
    SamplingRange,
)
from sandbox_aero.stopping.contracts import (
    DEFAULT_ASAPY_THRESHOLD,
    DEFAULT_CONFIDENCE_LEVEL,
    DEFAULT_K_CONFIRM,
    DEFAULT_N_MAX,
    DEFAULT_N_MIN,
    DEFAULT_RELATIVE_EPSILON,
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
)
