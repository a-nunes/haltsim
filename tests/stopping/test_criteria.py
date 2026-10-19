from dataclasses import replace

from sandbox_aero.stopping.criteria import asapy_stability_is_reached, fwci_precision_is_reached
from sandbox_aero.stopping.statistics import CheckpointEvidence

STABLE = CheckpointEvidence(
    cumulative_sample_count=10,
    mean_estimate=100.0,
    confidence_level=0.95,
    ci_lower=99.0,
    ci_upper=101.0,
    ci_half_width=1.0,
    relative_half_width=0.01,
    relative_change=0.01,
    standard_deviation=2.0,
    relative_standard_deviation_change=0.01,
)


def test_fwci_precision_requires_n_min_and_inclusive_threshold():
    assert fwci_precision_is_reached(STABLE, n_min=10, relative_epsilon=0.01)
    assert not fwci_precision_is_reached(STABLE, n_min=11, relative_epsilon=0.01)
    assert not fwci_precision_is_reached(STABLE, n_min=10, relative_epsilon=0.009)
    assert not fwci_precision_is_reached(
        replace(STABLE, relative_half_width=None), n_min=1, relative_epsilon=1.0
    )


def test_asapy_stability_requires_mean_and_deviation_stability_after_n_min():
    assert asapy_stability_is_reached(STABLE, n_min=10, threshold=0.01)
    assert not asapy_stability_is_reached(STABLE, n_min=11, threshold=0.01)
    unstable_deviation = replace(STABLE, relative_standard_deviation_change=0.02)
    assert not asapy_stability_is_reached(unstable_deviation, n_min=10, threshold=0.01)
    assert not asapy_stability_is_reached(
        replace(STABLE, relative_change=None), n_min=1, threshold=1.0
    )
