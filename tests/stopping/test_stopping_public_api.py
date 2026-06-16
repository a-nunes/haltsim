import importlib
import sys

import sandbox_aero.stopping.contracts as contracts
import sandbox_aero.stopping.criteria as criteria
import sandbox_aero.stopping.statistics as statistics
from sandbox_aero.stopping import (
    CheckpointEvidence,
    StoppingConfig,
    StoppingDecision,
    calculate_checkpoint_evidence,
    evaluate_stopping_checkpoint,
)

EXPECTED_CONTRACT_API = (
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
EXPECTED_CRITERIA_API = (
    "evaluate_asapy_relative_change_checkpoint",
    "evaluate_confirmed_fwci_checkpoint",
    "evaluate_fixed_budget_checkpoint",
    "evaluate_naive_fwci_checkpoint",
    "evaluate_stopping_checkpoint",
)
EXPECTED_STATISTICS_API = (
    "CheckpointEvidence",
    "calculate_checkpoint_evidence",
)
EXPECTED_PUBLIC_API = EXPECTED_CONTRACT_API + EXPECTED_CRITERIA_API + EXPECTED_STATISTICS_API


def test_public_stopping_imports_succeed():
    assert StoppingConfig is contracts.StoppingConfig
    assert StoppingDecision is contracts.StoppingDecision
    assert CheckpointEvidence is statistics.CheckpointEvidence
    assert calculate_checkpoint_evidence is statistics.calculate_checkpoint_evidence
    assert evaluate_stopping_checkpoint is criteria.evaluate_stopping_checkpoint


def test_stopping_all_contains_only_public_contracts_for_this_task():
    stopping_package = importlib.import_module("sandbox_aero.stopping")

    assert stopping_package.__all__ == EXPECTED_PUBLIC_API


def test_reexported_symbols_match_internal_definitions():
    stopping_package = importlib.import_module("sandbox_aero.stopping")

    for symbol in EXPECTED_CONTRACT_API:
        assert getattr(stopping_package, symbol) is getattr(contracts, symbol)
    for symbol in EXPECTED_CRITERIA_API:
        assert getattr(stopping_package, symbol) is getattr(criteria, symbol)
    for symbol in EXPECTED_STATISTICS_API:
        assert getattr(stopping_package, symbol) is getattr(statistics, symbol)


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
