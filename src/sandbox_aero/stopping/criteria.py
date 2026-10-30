"""Pure checkpoint conditions shared by online stopping procedures; no cap, no IO."""

from sandbox_aero.stopping.statistics import CheckpointEvidence


def fwci_precision_is_reached(
    evidence: CheckpointEvidence, *, n_min: int, relative_epsilon: float
) -> bool:
    """Evaluate eligible relative precision only; never apply an operational cap.

    Thresholds must come from a validated procedure configuration.
    """
    return (
        evidence.cumulative_sample_count >= n_min
        and evidence.relative_half_width is not None
        and evidence.relative_half_width <= relative_epsilon
    )


def asapy_stability_is_reached(
    evidence: CheckpointEvidence, *, n_min: int, threshold: float
) -> bool:
    """Pure local mean/deviation stability condition; validated config, no cap."""
    return (
        evidence.cumulative_sample_count >= n_min
        and evidence.relative_change is not None
        and evidence.relative_change <= threshold
        and evidence.relative_standard_deviation_change is not None
        and evidence.relative_standard_deviation_change <= threshold
    )


def asapy_basic_stop_is_reached(evidence: CheckpointEvidence, *, threshold: float) -> bool:
    """Real AsaPy ``basic_stop``: strict comparison and no minimum sample size."""
    return (
        evidence.relative_change is not None
        and evidence.relative_change < threshold
        and evidence.relative_standard_deviation_change is not None
        and evidence.relative_standard_deviation_change < threshold
    )
