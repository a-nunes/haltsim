import importlib
import sys

import sandbox_aero.stopping.contracts as contracts
from sandbox_aero.stopping import StoppingConfig, StoppingDecision

EXPECTED_PUBLIC_API = (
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


def test_public_stopping_imports_succeed():
    assert StoppingConfig is contracts.StoppingConfig
    assert StoppingDecision is contracts.StoppingDecision


def test_stopping_all_contains_only_public_contracts_for_this_task():
    stopping_package = importlib.import_module("sandbox_aero.stopping")

    assert stopping_package.__all__ == EXPECTED_PUBLIC_API


def test_reexported_symbols_match_internal_definitions():
    stopping_package = importlib.import_module("sandbox_aero.stopping")

    for symbol in EXPECTED_PUBLIC_API:
        assert getattr(stopping_package, symbol) is getattr(contracts, symbol)


def test_importing_stopping_package_is_side_effect_free(capsys, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    sys.modules.pop("sandbox_aero.stopping", None)
    sys.modules.pop("sandbox_aero.stopping.contracts", None)

    stopping_package = importlib.import_module("sandbox_aero.stopping")
    captured = capsys.readouterr()

    assert stopping_package.__all__ == EXPECTED_PUBLIC_API
    assert captured.out == ""
    assert captured.err == ""
    assert list(tmp_path.iterdir()) == []
