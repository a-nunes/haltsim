import dataclasses
from math import inf, nan

import pytest

from sandbox_aero.stopping import (
    CheckpointEvidence,
    calculate_checkpoint_evidence,
)


def test_one_sample_checkpoint_returns_mean_and_unavailable_interval_fields():
    evidence = calculate_checkpoint_evidence([123.4])

    assert evidence == CheckpointEvidence(
        cumulative_sample_count=1,
        mean_estimate=123.4,
        confidence_level=0.95,
        ci_lower=None,
        ci_upper=None,
        ci_half_width=None,
        relative_half_width=None,
        relative_change=None,
    )


def test_multi_sample_checkpoint_returns_two_sided_t_interval_fields():
    evidence = calculate_checkpoint_evidence([100.0, 102.0, 104.0, 106.0])

    assert evidence.cumulative_sample_count == 4
    assert evidence.mean_estimate == pytest.approx(103.0)
    assert evidence.confidence_level == 0.95
    assert evidence.ci_lower == pytest.approx(98.89147948647896)
    assert evidence.ci_upper == pytest.approx(107.10852051352104)
    assert evidence.ci_half_width == pytest.approx(4.108520513521041)
    assert evidence.relative_half_width == pytest.approx(0.03988854867496156)


def test_relative_half_width_uses_absolute_mean_denominator():
    positive_evidence = calculate_checkpoint_evidence([100.0, 102.0, 104.0, 106.0])
    negative_evidence = calculate_checkpoint_evidence([-100.0, -102.0, -104.0, -106.0])

    assert negative_evidence.mean_estimate == pytest.approx(-103.0)
    assert negative_evidence.ci_half_width == pytest.approx(positive_evidence.ci_half_width)
    assert negative_evidence.relative_half_width == pytest.approx(
        positive_evidence.relative_half_width
    )


@pytest.mark.parametrize(
    "samples",
    [
        [-1.0, 0.0, 1.0],
        [-1e-14, 1e-14],
    ],
)
def test_zero_or_near_zero_mean_does_not_return_misleading_relative_half_width(samples):
    evidence = calculate_checkpoint_evidence(samples)

    assert evidence.ci_half_width is not None
    assert evidence.relative_half_width is None


def test_first_checkpoint_reports_unavailable_relative_change():
    evidence = calculate_checkpoint_evidence([100.0, 110.0])

    assert evidence.relative_change is None


def test_later_checkpoint_calculates_relative_mean_and_standard_deviation_changes():
    evidence = calculate_checkpoint_evidence(
        [100.0, 110.0, 120.0, 130.0],
        previous_mean_estimate=100.0,
        previous_standard_deviation=10.0,
    )

    assert evidence.mean_estimate == pytest.approx(115.0)
    assert evidence.standard_deviation == pytest.approx(12.909944487358056)
    assert evidence.relative_change == pytest.approx(0.15)
    assert evidence.relative_standard_deviation_change == pytest.approx(0.2909944487358056)


@pytest.mark.parametrize(
    "previous_mean_estimate",
    [0.0, 1e-14, -1e-14, inf, -inf, nan, True, "100"],
)
def test_invalid_previous_mean_returns_unavailable_relative_change(previous_mean_estimate):
    evidence = calculate_checkpoint_evidence(
        [100.0, 110.0],
        previous_mean_estimate=previous_mean_estimate,
    )

    assert evidence.relative_change is None


@pytest.mark.parametrize(
    "samples",
    [
        [100.0, inf],
        [100.0, -inf],
        [100.0, nan],
        [100.0, True],
        [100.0, "bad"],
    ],
)
def test_non_finite_or_non_numeric_samples_are_rejected_without_convergence_evidence(samples):
    with pytest.raises(ValueError, match="samples"):
        calculate_checkpoint_evidence(samples)


@pytest.mark.parametrize("samples", [[], [[1.0], [2.0]], "123"])
def test_invalid_sample_sequences_are_rejected(samples):
    with pytest.raises(ValueError, match="samples"):
        calculate_checkpoint_evidence(samples)


@pytest.mark.parametrize("confidence_level", [0.0, 1.0, -0.1, 1.1, inf, nan, True, "0.95"])
def test_confidence_level_is_validated(confidence_level):
    with pytest.raises(ValueError, match="confidence_level"):
        calculate_checkpoint_evidence([100.0, 102.0], confidence_level=confidence_level)


def test_checkpoint_evidence_contract_is_immutable():
    evidence = calculate_checkpoint_evidence([100.0, 102.0])

    with pytest.raises(dataclasses.FrozenInstanceError):
        evidence.mean_estimate = 101.0


@pytest.mark.parametrize(
    "kwargs, message",
    [
        (
            {
                "cumulative_sample_count": 0,
                "mean_estimate": 100.0,
                "confidence_level": 0.95,
                "ci_lower": None,
                "ci_upper": None,
                "ci_half_width": None,
                "relative_half_width": None,
                "relative_change": None,
            },
            "cumulative_sample_count",
        ),
        (
            {
                "cumulative_sample_count": 2,
                "mean_estimate": 100.0,
                "confidence_level": 0.95,
                "ci_lower": 99.0,
                "ci_upper": None,
                "ci_half_width": 1.0,
                "relative_half_width": None,
                "relative_change": None,
            },
            "CI fields",
        ),
        (
            {
                "cumulative_sample_count": 2,
                "mean_estimate": 100.0,
                "confidence_level": 0.95,
                "ci_lower": 101.0,
                "ci_upper": 99.0,
                "ci_half_width": 1.0,
                "relative_half_width": None,
                "relative_change": None,
            },
            "ci_lower",
        ),
    ],
)
def test_checkpoint_evidence_contract_rejects_inconsistent_fields(kwargs, message):
    with pytest.raises(ValueError, match=message):
        CheckpointEvidence(**kwargs)
