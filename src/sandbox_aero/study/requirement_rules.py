"""Adequacy requirement rules judged by the Wilson interval (v1.0 §7.3).

The judgment rule with target ``m`` and tolerated limit ``τ < m`` judges accuracy.
With ``τ == m`` the same table reduces exactly to the single-threshold rule of S1
and S2: meets if ``L >= m``, fails if ``U < m``, inconclusive otherwise.
No rounding is applied before deciding.
"""

from dataclasses import dataclass
from math import isfinite
from typing import Literal

from sandbox_aero.study.monte_carlo_precision import DEFAULT_CONFIDENCE_LEVEL, wilson_interval

MEETS = "meets"
MEETS_WITH_TOLERANCE = "meets_with_tolerance"
FAILS = "fails"
INCONCLUSIVE = "inconclusive"
type RequirementOutcome = Literal["meets", "meets_with_tolerance", "fails", "inconclusive"]


@dataclass(frozen=True)
class RateRequirement:
    """Minimum campaign rate; a tolerated limit equal to the target (``tolerance == target``)
    is the single-threshold rule."""

    target: float
    tolerance: float

    def __post_init__(self) -> None:
        for name in ("target", "tolerance"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, int | float):
                raise ValueError(f"{name} must be numeric")
            if not isfinite(value) or not 0 < value < 1:
                raise ValueError(f"{name} must be between 0 and 1")
        if self.tolerance > self.target:
            raise ValueError("tolerance must not exceed target")


def single_threshold(threshold: float) -> RateRequirement:
    return RateRequirement(threshold, threshold)


def judge_interval(lower: float, upper: float, requirement: RateRequirement) -> RequirementOutcome:
    """Apply the judgment rule with target and tolerated limit (v1.0 §7.3) to ``(L, U)``."""
    if lower > upper:
        raise ValueError("interval bounds must be ordered")
    m, t = requirement.target, requirement.tolerance
    if lower >= t:
        return MEETS if upper >= m else MEETS_WITH_TOLERANCE
    return FAILS if upper < m else INCONCLUSIVE


@dataclass(frozen=True)
class RateJudgement:
    successes: int
    total: int
    rate: float
    wilson: tuple[float, float]
    target: float
    tolerance: float
    outcome: RequirementOutcome


def judge_rate(
    successes: int,
    total: int,
    requirement: RateRequirement,
    confidence_level: float = DEFAULT_CONFIDENCE_LEVEL,
) -> RateJudgement:
    lower, upper = wilson_interval(successes, total, confidence_level)
    return RateJudgement(
        successes,
        total,
        successes / total,
        (lower, upper),
        requirement.target,
        requirement.tolerance,
        judge_interval(lower, upper, requirement),
    )
