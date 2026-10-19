import dataclasses
from math import inf, nan

import pytest

from sandbox_aero.stopping.contracts import (
    DEFAULT_ASAPY_THRESHOLD,
    DEFAULT_CONFIDENCE_LEVEL,
    DEFAULT_K_CONFIRM,
    DEFAULT_N_MAX,
    DEFAULT_N_MIN,
    DEFAULT_RELATIVE_EPSILON,
    FINAL_STATE_N_MAX_REACHED,
    FINAL_STATE_STOPPED,
    METHOD_ROLE_BASELINE,
    METHOD_ROLE_HEURISTIC_BASELINE,
    METHOD_ROLE_RECOMMENDED_INITIAL_OPERATIONAL_CRITERION,
    STOP_REASON_ASAPY_RELATIVE_CHANGE_REACHED,
    STOP_REASON_CONFIRMED_FWCI_REACHED,
    STOP_REASON_FIXED_BUDGET_CONSUMED,
    STOP_REASON_FWCI_TOLERANCE_REACHED,
    STOP_REASON_N_MAX_REACHED,
    STOPPING_METHOD_ASAPY_RELATIVE_CHANGE,
    STOPPING_METHOD_CONFIRMED_FWCI,
    STOPPING_METHOD_FIXED_BUDGET,
    STOPPING_METHOD_NAIVE_FWCI,
    STOPPING_METHOD_ROLES,
    SUPPORTED_FINAL_STATES,
    SUPPORTED_STOP_REASONS,
    SUPPORTED_STOPPING_METHODS,
    StoppingConfig,
    StoppingDecision,
)

EXPECTED_STOPPING_METHODS = frozenset(
    {
        "fixed_budget",
        "naive_fwci",
        "confirmed_fwci",
        "asapy_relative_change",
    }
)
EXPECTED_FINAL_STATES = frozenset({"stopped", "n_max_reached"})
EXPECTED_STOP_REASONS = frozenset(
    {
        "fixed_budget_consumed",
        "fwci_tolerance_reached",
        "confirmed_fwci_reached",
        "asapy_relative_change_reached",
        "n_max_reached",
    }
)


def test_stopping_constants_define_exact_supported_methods_and_reasons():
    assert SUPPORTED_STOPPING_METHODS == EXPECTED_STOPPING_METHODS
    assert SUPPORTED_FINAL_STATES == EXPECTED_FINAL_STATES
    assert SUPPORTED_STOP_REASONS == EXPECTED_STOP_REASONS
    assert STOPPING_METHOD_FIXED_BUDGET == "fixed_budget"
    assert STOPPING_METHOD_NAIVE_FWCI == "naive_fwci"
    assert STOPPING_METHOD_CONFIRMED_FWCI == "confirmed_fwci"
    assert STOPPING_METHOD_ASAPY_RELATIVE_CHANGE == "asapy_relative_change"
    assert FINAL_STATE_STOPPED == "stopped"
    assert FINAL_STATE_N_MAX_REACHED == "n_max_reached"
    assert STOP_REASON_FIXED_BUDGET_CONSUMED == "fixed_budget_consumed"
    assert STOP_REASON_FWCI_TOLERANCE_REACHED == "fwci_tolerance_reached"
    assert STOP_REASON_CONFIRMED_FWCI_REACHED == "confirmed_fwci_reached"
    assert STOP_REASON_ASAPY_RELATIVE_CHANGE_REACHED == "asapy_relative_change_reached"
    assert STOP_REASON_N_MAX_REACHED == "n_max_reached"


def test_method_role_labels_preserve_safe_interpretation_contract():
    assert STOPPING_METHOD_ROLES == {
        STOPPING_METHOD_FIXED_BUDGET: METHOD_ROLE_BASELINE,
        STOPPING_METHOD_NAIVE_FWCI: METHOD_ROLE_BASELINE,
        STOPPING_METHOD_CONFIRMED_FWCI: METHOD_ROLE_RECOMMENDED_INITIAL_OPERATIONAL_CRITERION,
        STOPPING_METHOD_ASAPY_RELATIVE_CHANGE: METHOD_ROLE_HEURISTIC_BASELINE,
    }
    assert METHOD_ROLE_BASELINE == "baseline"
    assert (
        METHOD_ROLE_RECOMMENDED_INITIAL_OPERATIONAL_CRITERION
        == "recommended_initial_operational_criterion"
    )
    assert METHOD_ROLE_HEURISTIC_BASELINE == "heuristic_baseline"


@pytest.mark.parametrize(
    "field_name, expected_value",
    [
        ("confidence_level", DEFAULT_CONFIDENCE_LEVEL),
        ("relative_epsilon", DEFAULT_RELATIVE_EPSILON),
        ("n_min", DEFAULT_N_MIN),
        ("n_max", DEFAULT_N_MAX),
        ("k_confirm", DEFAULT_K_CONFIRM),
        ("asapy_threshold", DEFAULT_ASAPY_THRESHOLD),
    ],
)
def test_stopping_config_uses_stable_defaults(field_name, expected_value):
    config = StoppingConfig(method=STOPPING_METHOD_CONFIRMED_FWCI)

    assert getattr(config, field_name) == expected_value
    assert config.fixed_budget == DEFAULT_N_MAX


def test_stopping_config_is_immutable():
    config = StoppingConfig(method=STOPPING_METHOD_NAIVE_FWCI)

    with pytest.raises(dataclasses.FrozenInstanceError):
        config.n_max = 2000


def test_stopping_config_preserves_distinct_fwci_and_asapy_threshold_fields():
    config = StoppingConfig(
        method=STOPPING_METHOD_ASAPY_RELATIVE_CHANGE,
        relative_epsilon=0.03,
        asapy_threshold=0.01,
    )

    assert config.relative_epsilon == 0.03
    assert config.asapy_threshold == 0.01


def test_unknown_method_rejects_with_supported_methods_message():
    with pytest.raises(ValueError) as exc_info:
        StoppingConfig(method="unknown")

    message = str(exc_info.value)
    assert "method" in message
    for method in EXPECTED_STOPPING_METHODS:
        assert method in message


@pytest.mark.parametrize("field_name", ["n_min", "n_max", "k_confirm", "fixed_budget"])
@pytest.mark.parametrize("invalid_value", [True, 10.5, "10"])
def test_integer_count_fields_reject_booleans_floats_and_strings(field_name, invalid_value):
    kwargs = {field_name: invalid_value}

    with pytest.raises(ValueError, match=field_name):
        StoppingConfig(method=STOPPING_METHOD_CONFIRMED_FWCI, **kwargs)


@pytest.mark.parametrize("field_name", ["n_min", "n_max", "k_confirm", "fixed_budget"])
@pytest.mark.parametrize("invalid_value", [0, -1])
def test_count_fields_reject_zero_and_negative_values(field_name, invalid_value):
    kwargs = {field_name: invalid_value}

    with pytest.raises(ValueError, match=field_name):
        StoppingConfig(method=STOPPING_METHOD_CONFIRMED_FWCI, **kwargs)


def test_n_min_greater_than_n_max_rejects_with_clear_message():
    with pytest.raises(ValueError, match="n_min.*n_max"):
        StoppingConfig(method=STOPPING_METHOD_NAIVE_FWCI, n_min=101, n_max=100)


def test_k_confirm_zero_rejects_with_clear_message():
    with pytest.raises(ValueError, match="k_confirm"):
        StoppingConfig(method=STOPPING_METHOD_CONFIRMED_FWCI, k_confirm=0)


@pytest.mark.parametrize("invalid_value", [0, 1, -0.1, 1.1, inf, -inf, nan, True, "0.95"])
def test_confidence_level_rejects_invalid_values(invalid_value):
    with pytest.raises(ValueError, match="confidence_level"):
        StoppingConfig(method=STOPPING_METHOD_NAIVE_FWCI, confidence_level=invalid_value)


@pytest.mark.parametrize("field_name", ["relative_epsilon", "asapy_threshold"])
@pytest.mark.parametrize("invalid_value", [0, -0.01, inf, -inf, nan, True, "0.02"])
def test_thresholds_reject_non_positive_non_finite_and_non_numeric_values(
    field_name,
    invalid_value,
):
    kwargs = {field_name: invalid_value}

    with pytest.raises(ValueError, match=field_name):
        StoppingConfig(method=STOPPING_METHOD_CONFIRMED_FWCI, **kwargs)


def test_fixed_budget_defaults_to_n_max_and_rejects_values_greater_than_n_max():
    config = StoppingConfig(method=STOPPING_METHOD_FIXED_BUDGET, n_max=500)

    assert config.fixed_budget == 500
    with pytest.raises(ValueError, match="fixed_budget.*n_max"):
        StoppingConfig(method=STOPPING_METHOD_FIXED_BUDGET, n_max=500, fixed_budget=501)


def test_stopping_decision_is_immutable_and_has_explicit_defaults():
    decision = StoppingDecision(
        should_stop=True,
        final_state=FINAL_STATE_STOPPED,
        stop_reason=STOP_REASON_CONFIRMED_FWCI_REACHED,
    )

    assert decision.should_stop is True
    assert decision.final_state == FINAL_STATE_STOPPED
    assert decision.stop_reason == STOP_REASON_CONFIRMED_FWCI_REACHED
    assert decision.confirmation_count == 0
    with pytest.raises(dataclasses.FrozenInstanceError):
        decision.confirmation_count = 1


@pytest.mark.parametrize("invalid_value", [1, "yes", None])
def test_stopping_decision_rejects_non_boolean_should_stop(invalid_value):
    with pytest.raises(ValueError, match="should_stop"):
        StoppingDecision(
            should_stop=invalid_value,
            final_state=FINAL_STATE_STOPPED,
            stop_reason=STOP_REASON_FIXED_BUDGET_CONSUMED,
        )


@pytest.mark.parametrize("invalid_state", ["finished", 1, None])
def test_stopping_decision_rejects_invalid_final_state(invalid_state):
    with pytest.raises(ValueError, match="final_state"):
        StoppingDecision(
            should_stop=True,
            final_state=invalid_state,
            stop_reason=STOP_REASON_FIXED_BUDGET_CONSUMED,
        )


@pytest.mark.parametrize("invalid_reason", ["finished", 1, None])
def test_stopping_decision_rejects_invalid_stop_reason(invalid_reason):
    with pytest.raises(ValueError, match="stop_reason"):
        StoppingDecision(
            should_stop=True,
            final_state=FINAL_STATE_STOPPED,
            stop_reason=invalid_reason,
        )


@pytest.mark.parametrize("invalid_value", [True, 1.5, "1", -1])
def test_stopping_decision_rejects_invalid_confirmation_count(invalid_value):
    with pytest.raises(ValueError, match="confirmation_count"):
        StoppingDecision(
            should_stop=True,
            final_state=FINAL_STATE_STOPPED,
            stop_reason=STOP_REASON_FWCI_TOLERANCE_REACHED,
            confirmation_count=invalid_value,
        )
