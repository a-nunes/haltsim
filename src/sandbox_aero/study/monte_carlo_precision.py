"""Monte Carlo precision of study metrics (v1.0 §10): Wilson for rates, Student t for means."""

from collections.abc import Sequence
from dataclasses import dataclass
from math import isfinite, sqrt
from statistics import NormalDist

import numpy as np
from scipy.stats import t as student_t

DEFAULT_CONFIDENCE_LEVEL = 0.95


def wilson_interval(
    successes: int, total: int, confidence_level: float = DEFAULT_CONFIDENCE_LEVEL
) -> tuple[float, float]:
    """Two-sided Wilson score interval for a binomial rate; never rounded."""
    for name, value in (("successes", successes), ("total", total)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError(f"{name} must be an integer")
    if total < 1 or not 0 <= successes <= total:
        raise ValueError("require total >= 1 and 0 <= successes <= total")
    _validate_confidence_level(confidence_level)
    z = NormalDist().inv_cdf((1 + confidence_level) / 2)
    p = successes / total
    denominator = 1 + z * z / total
    center = (p + z * z / (2 * total)) / denominator
    half = z * sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / denominator
    return center - half, center + half


@dataclass(frozen=True)
class MeanEstimate:
    """Mean with Monte Carlo standard error s/sqrt(n) and Student t interval."""

    count: int
    mean: float
    standard_error: float | None
    interval: tuple[float, float] | None


def mean_t_interval(
    values: Sequence[float], confidence_level: float = DEFAULT_CONFIDENCE_LEVEL
) -> MeanEstimate:
    """Paired differences use this on per-campaign differences (paired t interval)."""
    _validate_confidence_level(confidence_level)
    array = np.asarray(values, dtype=float)
    if array.ndim != 1 or array.size == 0 or not np.isfinite(array).all():
        raise ValueError("values must be a nonempty finite sequence")
    mean = float(array.mean())
    if array.size < 2:
        return MeanEstimate(1, mean, None, None)
    standard_error = float(array.std(ddof=1) / sqrt(array.size))
    critical = float(student_t.ppf((1 + confidence_level) / 2, array.size - 1))
    half_width = critical * standard_error
    return MeanEstimate(
        int(array.size), mean, standard_error, (mean - half_width, mean + half_width)
    )


def _validate_confidence_level(value: float) -> None:
    if isinstance(value, bool) or not isinstance(value, int | float) or not isfinite(value):
        raise ValueError("confidence_level must be a finite number")
    if not 0 < value < 1:
        raise ValueError("confidence_level must be between 0 and 1")
