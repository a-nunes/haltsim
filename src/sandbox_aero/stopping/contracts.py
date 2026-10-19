"""Shared defaults and native stop reasons of the online stopping procedures."""

from typing import Final

DEFAULT_CONFIDENCE_LEVEL: Final = 0.95
DEFAULT_RELATIVE_EPSILON: Final = 0.02
DEFAULT_ASAPY_THRESHOLD: Final = 0.02

STOP_REASON_FIXED_BUDGET_CONSUMED: Final = "fixed_budget_consumed"
STOP_REASON_FWCI_TOLERANCE_REACHED: Final = "fwci_tolerance_reached"
STOP_REASON_CONFIRMED_FWCI_REACHED: Final = "confirmed_fwci_reached"
STOP_REASON_ASAPY_RELATIVE_CHANGE_REACHED: Final = "asapy_relative_change_reached"
