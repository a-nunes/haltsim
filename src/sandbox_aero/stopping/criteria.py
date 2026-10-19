"""Pure decision functions for campaign-level stopping criteria."""

from sandbox_aero.stopping.contracts import (
    FINAL_STATE_N_MAX_REACHED,
    FINAL_STATE_STOPPED,
    STOP_REASON_ASAPY_RELATIVE_CHANGE_REACHED,
    STOP_REASON_CONFIRMED_FWCI_REACHED,
    STOP_REASON_FIXED_BUDGET_CONSUMED,
    STOP_REASON_FWCI_TOLERANCE_REACHED,
    STOP_REASON_N_MAX_REACHED,
    STOPPING_METHOD_ASAPY_RELATIVE_CHANGE,
    STOPPING_METHOD_CONFIRMED_FWCI,
    STOPPING_METHOD_FIXED_BUDGET,
    STOPPING_METHOD_NAIVE_FWCI,
    StoppingConfig,
    StoppingDecision,
    StoppingMethod,
)
from sandbox_aero.stopping.statistics import CheckpointEvidence


def evaluate_stopping_checkpoint(
    config: StoppingConfig,
    evidence: CheckpointEvidence,
    *,
    prior_confirmation_count: int = 0,
) -> StoppingDecision:
    """Evaluate one accumulated checkpoint with the criterion selected in config."""
    if config.method == STOPPING_METHOD_FIXED_BUDGET:
        return evaluate_fixed_budget_checkpoint(config, evidence)
    if config.method == STOPPING_METHOD_NAIVE_FWCI:
        return evaluate_naive_fwci_checkpoint(config, evidence)
    if config.method == STOPPING_METHOD_CONFIRMED_FWCI:
        return evaluate_confirmed_fwci_checkpoint(
            config,
            evidence,
            prior_confirmation_count=prior_confirmation_count,
        )
    if config.method == STOPPING_METHOD_ASAPY_RELATIVE_CHANGE:
        return evaluate_asapy_relative_change_checkpoint(config, evidence)

    raise ValueError("config method is not supported")


def evaluate_fixed_budget_checkpoint(
    config: StoppingConfig,
    evidence: CheckpointEvidence,
) -> StoppingDecision:
    """Stop when the configured fixed sample budget has been consumed."""
    _validate_config_method(config, STOPPING_METHOD_FIXED_BUDGET)

    if evidence.cumulative_sample_count >= config.fixed_budget:
        return _stopped_decision(STOP_REASON_FIXED_BUDGET_CONSUMED)
    if _n_max_is_reached(config, evidence):
        return _n_max_reached_decision()
    return _continue_decision()


def evaluate_naive_fwci_checkpoint(
    config: StoppingConfig,
    evidence: CheckpointEvidence,
) -> StoppingDecision:
    """Stop on the first eligible FWCI relative-half-width threshold hit."""
    _validate_config_method(config, STOPPING_METHOD_NAIVE_FWCI)

    if fwci_precision_is_reached(
        evidence, n_min=config.n_min, relative_epsilon=config.relative_epsilon
    ):
        return _stopped_decision(STOP_REASON_FWCI_TOLERANCE_REACHED)
    if _n_max_is_reached(config, evidence):
        return _n_max_reached_decision()
    return _continue_decision()


def evaluate_confirmed_fwci_checkpoint(
    config: StoppingConfig,
    evidence: CheckpointEvidence,
    *,
    prior_confirmation_count: int = 0,
) -> StoppingDecision:
    """Track consecutive FWCI confirmations and stop when enough are reached."""
    _validate_config_method(config, STOPPING_METHOD_CONFIRMED_FWCI)
    _validate_prior_confirmation_count(prior_confirmation_count)

    confirmation_count = 0
    if fwci_precision_is_reached(
        evidence, n_min=config.n_min, relative_epsilon=config.relative_epsilon
    ):
        confirmation_count = prior_confirmation_count + 1

    if confirmation_count >= config.k_confirm:
        return _stopped_decision(
            STOP_REASON_CONFIRMED_FWCI_REACHED,
            confirmation_count=confirmation_count,
        )
    if _n_max_is_reached(config, evidence):
        return _n_max_reached_decision(confirmation_count=confirmation_count)
    return _continue_decision(confirmation_count=confirmation_count)


def evaluate_asapy_relative_change_checkpoint(
    config: StoppingConfig,
    evidence: CheckpointEvidence,
) -> StoppingDecision:
    """Stop on the AsaPy-inspired relative-change stabilization heuristic."""
    _validate_config_method(config, STOPPING_METHOD_ASAPY_RELATIVE_CHANGE)

    if asapy_stability_is_reached(evidence, n_min=config.n_min, threshold=config.asapy_threshold):
        return _stopped_decision(STOP_REASON_ASAPY_RELATIVE_CHANGE_REACHED)
    if _n_max_is_reached(config, evidence):
        return _n_max_reached_decision()
    return _continue_decision()


def _stopped_decision(stop_reason: str, *, confirmation_count: int = 0) -> StoppingDecision:
    return StoppingDecision(
        should_stop=True,
        final_state=FINAL_STATE_STOPPED,
        stop_reason=stop_reason,
        confirmation_count=confirmation_count,
    )


def _n_max_reached_decision(*, confirmation_count: int = 0) -> StoppingDecision:
    return StoppingDecision(
        should_stop=True,
        final_state=FINAL_STATE_N_MAX_REACHED,
        stop_reason=STOP_REASON_N_MAX_REACHED,
        confirmation_count=confirmation_count,
    )


def _continue_decision(*, confirmation_count: int = 0) -> StoppingDecision:
    return StoppingDecision(
        should_stop=False,
        confirmation_count=confirmation_count,
    )


def _adaptive_checkpoint_is_eligible(
    config: StoppingConfig,
    evidence: CheckpointEvidence,
) -> bool:
    return evidence.cumulative_sample_count >= config.n_min


def _n_max_is_reached(config: StoppingConfig, evidence: CheckpointEvidence) -> bool:
    return evidence.cumulative_sample_count >= config.n_max


def fwci_precision_is_reached(
    evidence: CheckpointEvidence, *, n_min: int, relative_epsilon: float
) -> bool:
    """Evaluate eligible relative precision only; never apply an operational cap.

    Thresholds must come from a validated procedure or stopping configuration.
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


def _validate_config_method(config: StoppingConfig, expected_method: StoppingMethod) -> None:
    if config.method != expected_method:
        raise ValueError(f"config method must be {expected_method}")


def _validate_prior_confirmation_count(prior_confirmation_count: int) -> None:
    if isinstance(prior_confirmation_count, bool) or not isinstance(prior_confirmation_count, int):
        raise ValueError("prior_confirmation_count must be an integer")
    if prior_confirmation_count < 0:
        raise ValueError("prior_confirmation_count must be non-negative")


__all__ = (
    "evaluate_asapy_relative_change_checkpoint",
    "evaluate_confirmed_fwci_checkpoint",
    "evaluate_fixed_budget_checkpoint",
    "evaluate_naive_fwci_checkpoint",
    "evaluate_stopping_checkpoint",
)
