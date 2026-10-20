from math import sqrt
from statistics import NormalDist

import numpy as np
import pytest
from scipy.stats import t as student_t

from sandbox_aero.study.monte_carlo_precision import mean_t_interval, wilson_interval
from sandbox_aero.study.requirement_rules import (
    FAILS,
    INCONCLUSIVE,
    MEETS,
    MEETS_WITH_TOLERANCE,
    RateRequirement,
    judge_interval,
    judge_rate,
    single_threshold,
)

ACCURACY = RateRequirement(target=0.95, tolerance=0.93)


@pytest.mark.parametrize(
    "successes,lower,upper,outcome",
    [
        (2413, 0.9408, 0.9578, MEETS),
        (2388, 0.9303, 0.9487, MEETS_WITH_TOLERANCE),
        (2362, 0.9193, 0.9392, FAILS),
    ],
)
def test_known_wilson_values_for_2540_campaigns(successes, lower, upper, outcome):
    judgement = judge_rate(successes, 2540, ACCURACY)
    assert judgement.wilson == pytest.approx((lower, upper), abs=5e-5)
    assert judgement.outcome == outcome


def test_wilson_matches_closed_form():
    z = NormalDist().inv_cdf(0.975)
    n, k = 400, 376
    p = k / n
    center = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    assert wilson_interval(k, n) == pytest.approx((center - half, center + half), rel=1e-15)
    with pytest.raises(ValueError):
        wilson_interval(3, 2)


@pytest.mark.parametrize(
    "lower,upper,outcome",
    [
        (0.935, 0.955, MEETS),
        (0.931, 0.949, MEETS_WITH_TOLERANCE),
        (0.920, 0.940, FAILS),
        (0.925, 0.955, INCONCLUSIVE),
    ],
)
def test_three_outcome_rule_cells(lower, upper, outcome):
    assert judge_interval(lower, upper, ACCURACY) == outcome


@pytest.mark.parametrize(
    "lower,upper,outcome",
    [(0.90, 0.95, MEETS), (0.85, 0.8999, FAILS), (0.89, 0.91, INCONCLUSIVE)],
)
def test_single_threshold_rule_outcomes(lower, upper, outcome):
    assert judge_interval(lower, upper, single_threshold(0.90)) == outcome


def test_tolerance_cannot_exceed_target():
    with pytest.raises(ValueError):
        RateRequirement(target=0.93, tolerance=0.95)


def test_mean_t_interval_uses_monte_carlo_standard_error():
    values = [1.0, 2.0, 4.0, 7.0]
    estimate = mean_t_interval(values)
    se = np.std(values, ddof=1) / sqrt(4)
    q = student_t.ppf(0.975, 3)
    assert estimate.standard_error == pytest.approx(se)
    assert estimate.interval == pytest.approx((3.5 - q * se, 3.5 + q * se))
    assert mean_t_interval([2.0]).interval is None
