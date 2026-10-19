import pytest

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
)
from sandbox_aero.stopping.criteria import (
    evaluate_asapy_relative_change_checkpoint,
    evaluate_confirmed_fwci_checkpoint,
    evaluate_fixed_budget_checkpoint,
    evaluate_naive_fwci_checkpoint,
    evaluate_stopping_checkpoint,
)
from sandbox_aero.stopping.statistics import CheckpointEvidence


def make_checkpoint(
    cumulative_sample_count: int,
    *,
    relative_half_width: float | None = None,
    relative_change: float | None = None,
    relative_standard_deviation_change: float | None = None,
) -> CheckpointEvidence:
    return CheckpointEvidence(
        cumulative_sample_count=cumulative_sample_count,
        mean_estimate=100.0,
        confidence_level=0.95,
        ci_lower=99.0,
        ci_upper=101.0,
        ci_half_width=1.0,
        relative_half_width=relative_half_width,
        relative_change=relative_change,
        relative_standard_deviation_change=relative_standard_deviation_change,
    )


def assert_continue(decision, *, confirmation_count: int = 0):
    assert decision.should_stop is False
    assert decision.final_state is None
    assert decision.stop_reason is None
    assert decision.confirmation_count == confirmation_count


def assert_terminal(decision, *, final_state: str, stop_reason: str, confirmation_count: int = 0):
    assert decision.should_stop is True
    assert decision.final_state == final_state
    assert decision.stop_reason == stop_reason
    assert decision.confirmation_count == confirmation_count


def test_fixed_budget_does_not_stop_before_configured_budget():
    config = StoppingConfig(
        method=STOPPING_METHOD_FIXED_BUDGET,
        n_max=200,
        fixed_budget=150,
    )

    decision = evaluate_fixed_budget_checkpoint(config, make_checkpoint(100))

    assert_continue(decision)


def test_fixed_budget_stops_with_fixed_budget_consumed_when_configured_budget_is_consumed():
    config = StoppingConfig(
        method=STOPPING_METHOD_FIXED_BUDGET,
        n_max=200,
        fixed_budget=150,
    )

    decision = evaluate_fixed_budget_checkpoint(config, make_checkpoint(150))

    assert_terminal(
        decision,
        final_state=FINAL_STATE_STOPPED,
        stop_reason=STOP_REASON_FIXED_BUDGET_CONSUMED,
    )


def test_naive_fwci_does_not_stop_before_n_min_even_when_tolerance_is_reached():
    config = StoppingConfig(
        method=STOPPING_METHOD_NAIVE_FWCI,
        n_min=100,
        n_max=200,
        relative_epsilon=0.02,
    )

    decision = evaluate_naive_fwci_checkpoint(
        config,
        make_checkpoint(50, relative_half_width=0.01),
    )

    assert_continue(decision)


def test_naive_fwci_stops_on_first_eligible_relative_half_width_hit():
    config = StoppingConfig(
        method=STOPPING_METHOD_NAIVE_FWCI,
        n_min=100,
        n_max=200,
        relative_epsilon=0.02,
    )

    miss_decision = evaluate_naive_fwci_checkpoint(
        config,
        make_checkpoint(100, relative_half_width=0.03),
    )
    hit_decision = evaluate_naive_fwci_checkpoint(
        config,
        make_checkpoint(150, relative_half_width=0.02),
    )

    assert_continue(miss_decision)
    assert_terminal(
        hit_decision,
        final_state=FINAL_STATE_STOPPED,
        stop_reason=STOP_REASON_FWCI_TOLERANCE_REACHED,
    )


def test_naive_fwci_reports_n_max_reached_when_tolerance_is_not_satisfied_by_n_max():
    config = StoppingConfig(
        method=STOPPING_METHOD_NAIVE_FWCI,
        n_min=100,
        n_max=200,
        relative_epsilon=0.02,
    )

    decision = evaluate_naive_fwci_checkpoint(
        config,
        make_checkpoint(200, relative_half_width=0.03),
    )

    assert_terminal(
        decision,
        final_state=FINAL_STATE_N_MAX_REACHED,
        stop_reason=STOP_REASON_N_MAX_REACHED,
    )


def test_confirmed_fwci_increments_confirmation_count_for_consecutive_qualifying_checkpoint():
    config = StoppingConfig(
        method=STOPPING_METHOD_CONFIRMED_FWCI,
        n_min=100,
        n_max=200,
        k_confirm=2,
        relative_epsilon=0.02,
    )

    decision = evaluate_confirmed_fwci_checkpoint(
        config,
        make_checkpoint(100, relative_half_width=0.01),
        prior_confirmation_count=0,
    )

    assert_continue(decision, confirmation_count=1)


def test_confirmed_fwci_resets_confirmation_count_after_non_qualifying_checkpoint():
    config = StoppingConfig(
        method=STOPPING_METHOD_CONFIRMED_FWCI,
        n_min=100,
        n_max=200,
        k_confirm=2,
        relative_epsilon=0.02,
    )

    decision = evaluate_confirmed_fwci_checkpoint(
        config,
        make_checkpoint(150, relative_half_width=0.03),
        prior_confirmation_count=1,
    )

    assert_continue(decision, confirmation_count=0)


def test_confirmed_fwci_does_not_increment_before_n_min():
    config = StoppingConfig(
        method=STOPPING_METHOD_CONFIRMED_FWCI,
        n_min=100,
        n_max=200,
        k_confirm=2,
        relative_epsilon=0.02,
    )

    decision = evaluate_confirmed_fwci_checkpoint(
        config,
        make_checkpoint(50, relative_half_width=0.01),
        prior_confirmation_count=1,
    )

    assert_continue(decision, confirmation_count=0)


def test_confirmed_fwci_stops_only_when_required_confirmation_count_is_reached():
    config = StoppingConfig(
        method=STOPPING_METHOD_CONFIRMED_FWCI,
        n_min=100,
        n_max=200,
        k_confirm=2,
        relative_epsilon=0.02,
    )

    decision = evaluate_confirmed_fwci_checkpoint(
        config,
        make_checkpoint(150, relative_half_width=0.01),
        prior_confirmation_count=1,
    )

    assert_terminal(
        decision,
        final_state=FINAL_STATE_STOPPED,
        stop_reason=STOP_REASON_CONFIRMED_FWCI_REACHED,
        confirmation_count=2,
    )


def test_confirmed_fwci_reports_n_max_reached_when_confirmations_are_not_satisfied_by_n_max():
    config = StoppingConfig(
        method=STOPPING_METHOD_CONFIRMED_FWCI,
        n_min=100,
        n_max=200,
        k_confirm=2,
        relative_epsilon=0.02,
    )

    decision = evaluate_confirmed_fwci_checkpoint(
        config,
        make_checkpoint(200, relative_half_width=0.01),
        prior_confirmation_count=0,
    )

    assert_terminal(
        decision,
        final_state=FINAL_STATE_N_MAX_REACHED,
        stop_reason=STOP_REASON_N_MAX_REACHED,
        confirmation_count=1,
    )


def test_asapy_relative_change_does_not_stop_before_previous_checkpoint_evidence_exists():
    config = StoppingConfig(
        method=STOPPING_METHOD_ASAPY_RELATIVE_CHANGE,
        n_min=100,
        n_max=200,
        asapy_threshold=0.02,
    )

    decision = evaluate_asapy_relative_change_checkpoint(
        config,
        make_checkpoint(100, relative_change=None),
    )

    assert_continue(decision)


def test_asapy_relative_change_does_not_stop_before_n_min_even_when_threshold_is_reached():
    config = StoppingConfig(
        method=STOPPING_METHOD_ASAPY_RELATIVE_CHANGE,
        n_min=100,
        n_max=200,
        asapy_threshold=0.02,
    )

    decision = evaluate_asapy_relative_change_checkpoint(
        config,
        make_checkpoint(50, relative_change=0.01),
    )

    assert_continue(decision)


def test_asapy_relative_change_uses_asapy_threshold_not_relative_epsilon():
    config = StoppingConfig(
        method=STOPPING_METHOD_ASAPY_RELATIVE_CHANGE,
        n_min=100,
        n_max=200,
        relative_epsilon=0.50,
        asapy_threshold=0.02,
    )

    decision = evaluate_asapy_relative_change_checkpoint(
        config,
        make_checkpoint(100, relative_change=0.03),
    )

    assert_continue(decision)


def test_asapy_relative_change_requires_mean_and_standard_deviation_stability():
    config = StoppingConfig(
        method=STOPPING_METHOD_ASAPY_RELATIVE_CHANGE,
        n_min=100,
        n_max=200,
        asapy_threshold=0.02,
    )

    unstable_deviation = evaluate_asapy_relative_change_checkpoint(
        config,
        make_checkpoint(
            150,
            relative_change=0.01,
            relative_standard_deviation_change=0.03,
        ),
    )
    stable_checkpoint = evaluate_asapy_relative_change_checkpoint(
        config,
        make_checkpoint(
            150,
            relative_change=0.02,
            relative_standard_deviation_change=0.02,
        ),
    )

    assert_continue(unstable_deviation)
    assert_terminal(
        stable_checkpoint,
        final_state=FINAL_STATE_STOPPED,
        stop_reason=STOP_REASON_ASAPY_RELATIVE_CHANGE_REACHED,
    )


def test_asapy_relative_change_reports_n_max_reached_when_threshold_is_not_satisfied_by_n_max():
    config = StoppingConfig(
        method=STOPPING_METHOD_ASAPY_RELATIVE_CHANGE,
        n_min=100,
        n_max=200,
        asapy_threshold=0.02,
    )

    decision = evaluate_asapy_relative_change_checkpoint(
        config,
        make_checkpoint(200, relative_change=0.03),
    )

    assert_terminal(
        decision,
        final_state=FINAL_STATE_N_MAX_REACHED,
        stop_reason=STOP_REASON_N_MAX_REACHED,
    )


def test_stopping_checkpoint_entry_point_dispatches_to_configured_method_with_state():
    config = StoppingConfig(
        method=STOPPING_METHOD_CONFIRMED_FWCI,
        n_min=100,
        n_max=200,
        k_confirm=2,
        relative_epsilon=0.02,
    )

    decision = evaluate_stopping_checkpoint(
        config,
        make_checkpoint(150, relative_half_width=0.01),
        prior_confirmation_count=1,
    )

    assert_terminal(
        decision,
        final_state=FINAL_STATE_STOPPED,
        stop_reason=STOP_REASON_CONFIRMED_FWCI_REACHED,
        confirmation_count=2,
    )


@pytest.mark.parametrize(
    "evaluator, config",
    [
        (
            evaluate_fixed_budget_checkpoint,
            StoppingConfig(method=STOPPING_METHOD_NAIVE_FWCI, n_max=200),
        ),
        (
            evaluate_naive_fwci_checkpoint,
            StoppingConfig(method=STOPPING_METHOD_FIXED_BUDGET, n_max=200),
        ),
        (
            evaluate_asapy_relative_change_checkpoint,
            StoppingConfig(method=STOPPING_METHOD_CONFIRMED_FWCI, n_max=200),
        ),
    ],
)
def test_per_criterion_evaluators_reject_mismatched_config_methods(evaluator, config):
    with pytest.raises(ValueError, match="config method"):
        evaluator(config, make_checkpoint(100))


@pytest.mark.parametrize("invalid_value", [True, 1.5, "1", -1])
def test_confirmed_fwci_rejects_invalid_prior_confirmation_count(invalid_value):
    config = StoppingConfig(
        method=STOPPING_METHOD_CONFIRMED_FWCI,
        n_min=100,
        n_max=200,
        k_confirm=2,
    )

    with pytest.raises(ValueError, match="prior_confirmation_count"):
        evaluate_confirmed_fwci_checkpoint(
            config,
            make_checkpoint(100, relative_half_width=0.01),
            prior_confirmation_count=invalid_value,
        )


@pytest.mark.parametrize(
    ("method", "stop_reason", "prior_confirmation_count"),
    [
        (STOPPING_METHOD_FIXED_BUDGET, STOP_REASON_FIXED_BUDGET_CONSUMED, 0),
        (STOPPING_METHOD_NAIVE_FWCI, STOP_REASON_FWCI_TOLERANCE_REACHED, 0),
        (STOPPING_METHOD_CONFIRMED_FWCI, STOP_REASON_CONFIRMED_FWCI_REACHED, 1),
        (STOPPING_METHOD_ASAPY_RELATIVE_CHANGE, STOP_REASON_ASAPY_RELATIVE_CHANGE_REACHED, 0),
    ],
)
def test_satisfied_criterion_takes_precedence_over_cap(
    method, stop_reason, prior_confirmation_count
):
    config = StoppingConfig(method=method, n_min=50, n_max=300, fixed_budget=300, k_confirm=2)
    checkpoint = make_checkpoint(
        config.n_max,
        relative_half_width=config.relative_epsilon,
        relative_change=config.asapy_threshold,
        relative_standard_deviation_change=config.asapy_threshold,
    )

    decision = evaluate_stopping_checkpoint(
        config, checkpoint, prior_confirmation_count=prior_confirmation_count
    )

    assert_terminal(
        decision,
        final_state=FINAL_STATE_STOPPED,
        stop_reason=stop_reason,
        confirmation_count=2 if method == STOPPING_METHOD_CONFIRMED_FWCI else 0,
    )


def test_short_checkpoint_sequence_produces_expected_stop_reason_for_each_method():
    checkpoints = [
        make_checkpoint(50, relative_half_width=0.01, relative_change=None),
        make_checkpoint(
            100,
            relative_half_width=0.03,
            relative_change=0.03,
            relative_standard_deviation_change=0.03,
        ),
        make_checkpoint(
            150,
            relative_half_width=0.015,
            relative_change=0.025,
            relative_standard_deviation_change=0.025,
        ),
        make_checkpoint(
            200,
            relative_half_width=0.01,
            relative_change=0.015,
            relative_standard_deviation_change=0.015,
        ),
    ]
    configs = [
        StoppingConfig(
            method=STOPPING_METHOD_FIXED_BUDGET,
            n_min=100,
            n_max=200,
            fixed_budget=150,
        ),
        StoppingConfig(
            method=STOPPING_METHOD_NAIVE_FWCI,
            n_min=100,
            n_max=200,
            relative_epsilon=0.02,
        ),
        StoppingConfig(
            method=STOPPING_METHOD_CONFIRMED_FWCI,
            n_min=100,
            n_max=200,
            k_confirm=2,
            relative_epsilon=0.02,
        ),
        StoppingConfig(
            method=STOPPING_METHOD_ASAPY_RELATIVE_CHANGE,
            n_min=100,
            n_max=200,
            asapy_threshold=0.02,
        ),
    ]

    decisions = {config.method: evaluate_sequence(config, checkpoints) for config in configs}

    assert decisions[STOPPING_METHOD_FIXED_BUDGET].stop_reason == STOP_REASON_FIXED_BUDGET_CONSUMED
    assert decisions[STOPPING_METHOD_NAIVE_FWCI].stop_reason == STOP_REASON_FWCI_TOLERANCE_REACHED
    assert (
        decisions[STOPPING_METHOD_CONFIRMED_FWCI].stop_reason == STOP_REASON_CONFIRMED_FWCI_REACHED
    )
    assert decisions[STOPPING_METHOD_CONFIRMED_FWCI].confirmation_count == 2
    assert (
        decisions[STOPPING_METHOD_ASAPY_RELATIVE_CHANGE].stop_reason
        == STOP_REASON_ASAPY_RELATIVE_CHANGE_REACHED
    )


def evaluate_sequence(config: StoppingConfig, checkpoints: list[CheckpointEvidence]):
    confirmation_count = 0
    for checkpoint in checkpoints:
        decision = evaluate_stopping_checkpoint(
            config,
            checkpoint,
            prior_confirmation_count=confirmation_count,
        )
        confirmation_count = decision.confirmation_count
        if decision.should_stop:
            return decision
    raise AssertionError("sequence did not produce a terminal stopping decision")
