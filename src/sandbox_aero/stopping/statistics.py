"""Statistical evidence helpers for campaign checkpoints."""

from collections.abc import Iterable
from dataclasses import dataclass
from math import isfinite, sqrt
from typing import Final

import numpy as np
from scipy import stats

from sandbox_aero.stopping.contracts import DEFAULT_CONFIDENCE_LEVEL

_MIN_RELATIVE_DENOMINATOR: Final = 1e-12


@dataclass(frozen=True)
class CheckpointEvidence:
    """Accumulated statistical evidence available at one batch checkpoint."""

    cumulative_sample_count: int
    mean_estimate: float
    confidence_level: float
    ci_lower: float | None
    ci_upper: float | None
    ci_half_width: float | None
    relative_half_width: float | None
    relative_change: float | None
    standard_deviation: float | None = None
    relative_standard_deviation_change: float | None = None

    def __post_init__(self) -> None:
        """Validate explicit availability and finite numeric evidence fields."""
        _validate_positive_integer("cumulative_sample_count", self.cumulative_sample_count)
        _validate_probability("confidence_level", self.confidence_level)
        _validate_finite_number("mean_estimate", self.mean_estimate)
        _validate_ci_fields(
            self.cumulative_sample_count,
            self.ci_lower,
            self.ci_upper,
            self.ci_half_width,
        )
        _validate_optional_non_negative_finite_number(
            "relative_half_width",
            self.relative_half_width,
        )
        _validate_optional_non_negative_finite_number("relative_change", self.relative_change)
        _validate_optional_non_negative_finite_number(
            "standard_deviation",
            self.standard_deviation,
        )
        _validate_optional_non_negative_finite_number(
            "relative_standard_deviation_change",
            self.relative_standard_deviation_change,
        )


def calculate_checkpoint_evidence(
    samples: Iterable[float],
    *,
    confidence_level: float = DEFAULT_CONFIDENCE_LEVEL,
    previous_mean_estimate: float | None = None,
    previous_standard_deviation: float | None = None,
) -> CheckpointEvidence:
    """Calculate accumulated mean, t-interval, and relative checkpoint evidence."""
    _validate_probability("confidence_level", confidence_level)
    sample_values = _as_finite_sample_array(samples)
    sample_count = int(sample_values.size)
    mean_estimate = float(np.mean(sample_values))

    ci_lower = None
    ci_upper = None
    ci_half_width = None
    relative_half_width = None
    standard_deviation = None

    if sample_count >= 2:
        standard_deviation = float(np.std(sample_values, ddof=1))
        ci_half_width = _calculate_t_interval_half_width(
            sample_values,
            confidence_level,
            standard_deviation=standard_deviation,
        )
        ci_lower = mean_estimate - ci_half_width
        ci_upper = mean_estimate + ci_half_width
        relative_half_width = _calculate_relative_ratio(ci_half_width, mean_estimate)

    relative_change = _calculate_relative_change(
        mean_estimate,
        previous_estimate=previous_mean_estimate,
    )
    relative_standard_deviation_change = _calculate_relative_change(
        standard_deviation,
        previous_estimate=previous_standard_deviation,
    )

    return CheckpointEvidence(
        cumulative_sample_count=sample_count,
        mean_estimate=mean_estimate,
        confidence_level=float(confidence_level),
        ci_lower=ci_lower,
        ci_upper=ci_upper,
        ci_half_width=ci_half_width,
        relative_half_width=relative_half_width,
        relative_change=relative_change,
        standard_deviation=standard_deviation,
        relative_standard_deviation_change=relative_standard_deviation_change,
    )


def _as_finite_sample_array(samples: Iterable[float]) -> np.ndarray:
    if isinstance(samples, str | bytes):
        raise ValueError("samples must be a finite numeric sequence")

    try:
        sample_values = list(samples)
    except TypeError as exc:
        raise ValueError("samples must be a finite numeric sequence") from exc

    if not sample_values:
        raise ValueError("samples must not be empty")
    if any(isinstance(value, bool | np.bool_) for value in sample_values):
        raise ValueError("samples must contain only numeric values")

    try:
        raw_sample_array = np.asarray(sample_values)
        if np.issubdtype(raw_sample_array.dtype, np.bool_):
            raise ValueError("samples must contain only numeric values")
        sample_array = np.asarray(sample_values, dtype=float)
    except (TypeError, ValueError) as exc:
        raise ValueError("samples must contain only numeric values") from exc

    if sample_array.ndim != 1:
        raise ValueError("samples must be one-dimensional")
    if not np.all(np.isfinite(sample_array)):
        raise ValueError("samples must contain only finite values")

    return sample_array


def _calculate_t_interval_half_width(
    samples: np.ndarray,
    confidence_level: float,
    *,
    standard_deviation: float,
) -> float:
    degrees_of_freedom = int(samples.size - 1)
    alpha = 1.0 - confidence_level
    t_critical = float(stats.t.ppf(1.0 - alpha / 2.0, degrees_of_freedom))
    standard_error = standard_deviation / sqrt(float(samples.size))
    return float(t_critical * standard_error)


def _calculate_relative_change(
    estimate: float | None,
    *,
    previous_estimate: float | None,
) -> float | None:
    if estimate is None or previous_estimate is None:
        return None
    if isinstance(previous_estimate, bool) or not isinstance(previous_estimate, int | float):
        return None
    if not isfinite(float(previous_estimate)):
        return None

    absolute_change = abs(estimate - float(previous_estimate))
    return _calculate_relative_ratio(absolute_change, float(previous_estimate))


def _calculate_relative_ratio(numerator: float, denominator: float) -> float | None:
    if not isfinite(float(numerator)) or not isfinite(float(denominator)):
        return None
    absolute_denominator = abs(float(denominator))
    if absolute_denominator <= _MIN_RELATIVE_DENOMINATOR:
        return None
    return float(numerator) / absolute_denominator


def _validate_ci_fields(
    cumulative_sample_count: int,
    ci_lower: float | None,
    ci_upper: float | None,
    ci_half_width: float | None,
) -> None:
    ci_fields = (ci_lower, ci_upper, ci_half_width)
    if all(value is None for value in ci_fields):
        if cumulative_sample_count >= 2:
            raise ValueError(
                "CI fields must be available when cumulative_sample_count is at least 2"
            )
        return
    if cumulative_sample_count < 2:
        raise ValueError(
            "CI fields must be unavailable when cumulative_sample_count is less than 2"
        )
    if any(value is None for value in ci_fields):
        raise ValueError("CI fields must all be available or all unavailable")

    _validate_finite_number("ci_lower", ci_lower)
    _validate_finite_number("ci_upper", ci_upper)
    _validate_optional_non_negative_finite_number("ci_half_width", ci_half_width)
    if ci_lower > ci_upper:
        raise ValueError("ci_lower must be less than or equal to ci_upper")


def _validate_finite_number(name: str, value: float) -> None:
    if isinstance(value, bool) or not isinstance(value, int | float):
        raise ValueError(f"{name} must be a number")
    if not isfinite(float(value)):
        raise ValueError(f"{name} must be finite")


def _validate_optional_non_negative_finite_number(name: str, value: float | None) -> None:
    if value is None:
        return
    _validate_finite_number(name, value)
    if value < 0:
        raise ValueError(f"{name} must be non-negative")


def _validate_positive_integer(name: str, value: int) -> None:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} must be an integer")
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
    "CheckpointEvidence",
    "calculate_checkpoint_evidence",
)
