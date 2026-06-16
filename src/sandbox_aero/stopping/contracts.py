"""Domain contracts for campaign-level stopping criteria."""

from collections.abc import Mapping
from dataclasses import dataclass
from math import isfinite
from types import MappingProxyType
from typing import Final, Literal

StoppingMethod = Literal[
    "fixed_budget",
    "naive_fwci",
    "confirmed_fwci",
    "asapy_relative_change",
]

STOPPING_METHOD_FIXED_BUDGET: Final[StoppingMethod] = "fixed_budget"
STOPPING_METHOD_NAIVE_FWCI: Final[StoppingMethod] = "naive_fwci"
STOPPING_METHOD_CONFIRMED_FWCI: Final[StoppingMethod] = "confirmed_fwci"
STOPPING_METHOD_ASAPY_RELATIVE_CHANGE: Final[StoppingMethod] = "asapy_relative_change"
SUPPORTED_STOPPING_METHODS: Final[frozenset[StoppingMethod]] = frozenset(
    {
        STOPPING_METHOD_FIXED_BUDGET,
        STOPPING_METHOD_NAIVE_FWCI,
        STOPPING_METHOD_CONFIRMED_FWCI,
        STOPPING_METHOD_ASAPY_RELATIVE_CHANGE,
    }
)

FINAL_STATE_STOPPED: Final = "stopped"
FINAL_STATE_N_MAX_REACHED: Final = "n_max_reached"
SUPPORTED_FINAL_STATES: Final[frozenset[str]] = frozenset(
    {
        FINAL_STATE_STOPPED,
        FINAL_STATE_N_MAX_REACHED,
    }
)

STOP_REASON_FIXED_BUDGET_CONSUMED: Final = "fixed_budget_consumed"
STOP_REASON_FWCI_TOLERANCE_REACHED: Final = "fwci_tolerance_reached"
STOP_REASON_CONFIRMED_FWCI_REACHED: Final = "confirmed_fwci_reached"
STOP_REASON_ASAPY_RELATIVE_CHANGE_REACHED: Final = "asapy_relative_change_reached"
STOP_REASON_N_MAX_REACHED: Final = "n_max_reached"
SUPPORTED_STOP_REASONS: Final[frozenset[str]] = frozenset(
    {
        STOP_REASON_FIXED_BUDGET_CONSUMED,
        STOP_REASON_FWCI_TOLERANCE_REACHED,
        STOP_REASON_CONFIRMED_FWCI_REACHED,
        STOP_REASON_ASAPY_RELATIVE_CHANGE_REACHED,
        STOP_REASON_N_MAX_REACHED,
    }
)

METHOD_ROLE_BASELINE: Final = "baseline"
METHOD_ROLE_RECOMMENDED_INITIAL_OPERATIONAL_CRITERION: Final = (
    "recommended_initial_operational_criterion"
)
METHOD_ROLE_HEURISTIC_BASELINE: Final = "heuristic_baseline"
STOPPING_METHOD_ROLES: Final[Mapping[StoppingMethod, str]] = MappingProxyType(
    {
        STOPPING_METHOD_FIXED_BUDGET: METHOD_ROLE_BASELINE,
        STOPPING_METHOD_NAIVE_FWCI: METHOD_ROLE_BASELINE,
        STOPPING_METHOD_CONFIRMED_FWCI: METHOD_ROLE_RECOMMENDED_INITIAL_OPERATIONAL_CRITERION,
        STOPPING_METHOD_ASAPY_RELATIVE_CHANGE: METHOD_ROLE_HEURISTIC_BASELINE,
    }
)

DEFAULT_CONFIDENCE_LEVEL: Final = 0.95
DEFAULT_RELATIVE_EPSILON: Final = 0.02
DEFAULT_N_MIN: Final = 100
DEFAULT_N_MAX: Final = 1000
DEFAULT_K_CONFIRM: Final = 2
DEFAULT_ASAPY_THRESHOLD: Final = 0.02


@dataclass(frozen=True)
class StoppingConfig:
    """Configuration for one campaign-level stopping criterion."""

    method: StoppingMethod
    confidence_level: float = DEFAULT_CONFIDENCE_LEVEL
    relative_epsilon: float = DEFAULT_RELATIVE_EPSILON
    n_min: int = DEFAULT_N_MIN
    n_max: int = DEFAULT_N_MAX
    k_confirm: int = DEFAULT_K_CONFIRM
    asapy_threshold: float = DEFAULT_ASAPY_THRESHOLD
    fixed_budget: int | None = None

    def __post_init__(self) -> None:
        """Validate method, numeric thresholds, and sample-budget constraints."""
        if self.method not in SUPPORTED_STOPPING_METHODS:
            supported_methods = ", ".join(sorted(SUPPORTED_STOPPING_METHODS))
            raise ValueError(f"method must be one of: {supported_methods}")

        _validate_probability("confidence_level", self.confidence_level)
        _validate_positive_finite_number("relative_epsilon", self.relative_epsilon)
        _validate_positive_integer("n_min", self.n_min)
        _validate_positive_integer("n_max", self.n_max)

        if self.n_min > self.n_max:
            raise ValueError("n_min must be less than or equal to n_max")

        _validate_positive_integer("k_confirm", self.k_confirm)
        _validate_positive_finite_number("asapy_threshold", self.asapy_threshold)

        if self.fixed_budget is None:
            object.__setattr__(self, "fixed_budget", self.n_max)
            return

        _validate_positive_integer("fixed_budget", self.fixed_budget)
        if self.fixed_budget > self.n_max:
            raise ValueError("fixed_budget must be less than or equal to n_max")


@dataclass(frozen=True)
class StoppingDecision:
    """Decision returned by stopping criteria at a campaign checkpoint."""

    should_stop: bool
    final_state: str | None = None
    stop_reason: str | None = None
    confirmation_count: int = 0

    def __post_init__(self) -> None:
        """Validate stop fields only when a checkpoint is terminal."""
        if not isinstance(self.should_stop, bool):
            raise ValueError("should_stop must be a boolean")
        _validate_non_negative_integer("confirmation_count", self.confirmation_count)

        if not self.should_stop:
            if self.final_state is not None:
                raise ValueError("final_state must be unavailable when should_stop is false")
            if self.stop_reason is not None:
                raise ValueError("stop_reason must be unavailable when should_stop is false")
            return

        if not isinstance(self.final_state, str):
            raise ValueError("final_state must be a string")
        if self.final_state not in SUPPORTED_FINAL_STATES:
            supported_states = ", ".join(sorted(SUPPORTED_FINAL_STATES))
            raise ValueError(f"final_state must be one of: {supported_states}")
        if not isinstance(self.stop_reason, str):
            raise ValueError("stop_reason must be a string")
        if self.stop_reason not in SUPPORTED_STOP_REASONS:
            supported_reasons = ", ".join(sorted(SUPPORTED_STOP_REASONS))
            raise ValueError(f"stop_reason must be one of: {supported_reasons}")


def _validate_positive_integer(name: str, value: int) -> None:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} must be an integer")
    if value <= 0:
        raise ValueError(f"{name} must be positive")


def _validate_non_negative_integer(name: str, value: int) -> None:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} must be an integer")
    if value < 0:
        raise ValueError(f"{name} must be non-negative")


def _validate_positive_finite_number(name: str, value: float) -> None:
    if isinstance(value, bool) or not isinstance(value, int | float):
        raise ValueError(f"{name} must be a number")
    if not isfinite(float(value)):
        raise ValueError(f"{name} must be finite")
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
    "DEFAULT_ASAPY_THRESHOLD",
    "DEFAULT_CONFIDENCE_LEVEL",
    "DEFAULT_K_CONFIRM",
    "DEFAULT_N_MAX",
    "DEFAULT_N_MIN",
    "DEFAULT_RELATIVE_EPSILON",
    "FINAL_STATE_N_MAX_REACHED",
    "FINAL_STATE_STOPPED",
    "METHOD_ROLE_BASELINE",
    "METHOD_ROLE_HEURISTIC_BASELINE",
    "METHOD_ROLE_RECOMMENDED_INITIAL_OPERATIONAL_CRITERION",
    "STOPPING_METHOD_ASAPY_RELATIVE_CHANGE",
    "STOPPING_METHOD_CONFIRMED_FWCI",
    "STOPPING_METHOD_FIXED_BUDGET",
    "STOPPING_METHOD_NAIVE_FWCI",
    "STOPPING_METHOD_ROLES",
    "STOP_REASON_ASAPY_RELATIVE_CHANGE_REACHED",
    "STOP_REASON_CONFIRMED_FWCI_REACHED",
    "STOP_REASON_FIXED_BUDGET_CONSUMED",
    "STOP_REASON_FWCI_TOLERANCE_REACHED",
    "STOP_REASON_N_MAX_REACHED",
    "SUPPORTED_FINAL_STATES",
    "SUPPORTED_STOPPING_METHODS",
    "SUPPORTED_STOP_REASONS",
    "StoppingConfig",
    "StoppingDecision",
    "StoppingMethod",
)
