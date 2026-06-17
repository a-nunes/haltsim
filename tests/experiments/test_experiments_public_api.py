import importlib
import sys

import sandbox_aero.experiments.batch_execution as batch_execution
import sandbox_aero.experiments.reference_comparison as reference_comparison
import sandbox_aero.experiments.stopping_comparison as stopping_comparison
from sandbox_aero.experiments import (
    BATCH_PROGRESS_COLUMNS,
    REFERENCE_COMPARISON_COLUMNS,
    REFERENCE_SUMMARY_COLUMNS,
    SAMPLE_RESULT_COLUMNS,
    SAMPLE_RESULT_CORE_COLUMNS,
    SAMPLE_RESULT_DIAGNOSTIC_COLUMNS,
    BatchExecutionConfig,
    BatchExecutionEvidence,
    ReferenceComparisonConfig,
    ReferenceComparisonResult,
    StoppingComparisonResult,
    build_reference_comparison,
    build_reference_summary,
    build_stopping_comparison,
    execute_sampling_plan_in_batches,
)

EXPECTED_BATCH_EXECUTION_API = (
    "BatchExecutionConfig",
    "BatchExecutionEvidence",
    "execute_sampling_plan_in_batches",
    "BATCH_PROGRESS_COLUMNS",
    "SAMPLE_RESULT_COLUMNS",
    "SAMPLE_RESULT_CORE_COLUMNS",
    "SAMPLE_RESULT_DIAGNOSTIC_COLUMNS",
)
EXPECTED_STOPPING_COMPARISON_API = (
    "BATCH_HISTORY_COLUMNS",
    "DEFAULT_BATCH_SIZE",
    "DEFAULT_COMPARISON_SAMPLING_METHODS",
    "DEFAULT_COMPARISON_SEED",
    "DEFAULT_COMPARISON_STOPPING_METHODS",
    "DEFAULT_EVALUATION_MODES",
    "EVALUATION_MODE_OPERATIONAL_STOP",
    "EVALUATION_MODE_REPLAY",
    "FINAL_COMPARISON_COLUMNS",
    "SUPPORTED_EVALUATION_MODES",
    "StoppingComparisonResult",
    "build_batch_history",
    "build_default_stopping_configs",
    "build_final_comparison_table",
    "build_stopping_comparison",
)
EXPECTED_STOPPING_COMPARISON_API_ORDER = (
    "BATCH_HISTORY_COLUMNS",
    "DEFAULT_BATCH_SIZE",
    "DEFAULT_COMPARISON_SAMPLING_METHODS",
    "DEFAULT_COMPARISON_SEED",
    "DEFAULT_COMPARISON_STOPPING_METHODS",
    "DEFAULT_EVALUATION_MODES",
    "EVALUATION_MODE_OPERATIONAL_STOP",
    "EVALUATION_MODE_REPLAY",
    "FINAL_COMPARISON_COLUMNS",
    "REFERENCE_COMPARISON_COLUMNS",
    "SUPPORTED_EVALUATION_MODES",
    "StoppingComparisonResult",
    "build_batch_history",
    "build_default_stopping_configs",
    "build_final_comparison_table",
    "build_stopping_comparison",
)
EXPECTED_REFERENCE_COMPARISON_API = reference_comparison.__all__
EXPECTED_REFERENCE_COMPARISON_TAIL_API = tuple(
    symbol
    for symbol in EXPECTED_REFERENCE_COMPARISON_API
    if symbol != "REFERENCE_COMPARISON_COLUMNS"
)
EXPECTED_PUBLIC_API = (
    EXPECTED_BATCH_EXECUTION_API
    + EXPECTED_STOPPING_COMPARISON_API_ORDER
    + EXPECTED_REFERENCE_COMPARISON_TAIL_API
)
PRIVATE_REFERENCE_HELPERS = (
    "_build_campaign_tables",
    "_build_reference_comparison_table",
    "_build_reference_summary_row",
    "_execute_campaign_sampling_method",
    "_execute_reference_sampling_method",
    "_validate_reference_mode",
    "_validate_sampling_methods",
    "_REQUIRED_REFERENCE_SAMPLE_RESULT_COLUMNS",
)


def test_public_experiments_imports_succeed():
    assert BatchExecutionConfig is batch_execution.BatchExecutionConfig
    assert BatchExecutionEvidence is batch_execution.BatchExecutionEvidence
    assert execute_sampling_plan_in_batches is batch_execution.execute_sampling_plan_in_batches
    assert BATCH_PROGRESS_COLUMNS is batch_execution.BATCH_PROGRESS_COLUMNS
    assert SAMPLE_RESULT_COLUMNS is batch_execution.SAMPLE_RESULT_COLUMNS
    assert SAMPLE_RESULT_CORE_COLUMNS is batch_execution.SAMPLE_RESULT_CORE_COLUMNS
    assert SAMPLE_RESULT_DIAGNOSTIC_COLUMNS is batch_execution.SAMPLE_RESULT_DIAGNOSTIC_COLUMNS
    assert StoppingComparisonResult is stopping_comparison.StoppingComparisonResult
    assert build_stopping_comparison is stopping_comparison.build_stopping_comparison
    assert ReferenceComparisonConfig is reference_comparison.ReferenceComparisonConfig
    assert ReferenceComparisonResult is reference_comparison.ReferenceComparisonResult
    assert build_reference_comparison is reference_comparison.build_reference_comparison
    assert build_reference_summary is reference_comparison.build_reference_summary
    assert REFERENCE_SUMMARY_COLUMNS is reference_comparison.REFERENCE_SUMMARY_COLUMNS
    assert REFERENCE_COMPARISON_COLUMNS is reference_comparison.REFERENCE_COMPARISON_COLUMNS


def test_experiments_all_preserves_batch_execution_contracts():
    experiments_package = importlib.import_module("sandbox_aero.experiments")

    for symbol in EXPECTED_BATCH_EXECUTION_API:
        assert symbol in experiments_package.__all__


def test_experiments_all_contains_public_stopping_comparison_entry_points():
    experiments_package = importlib.import_module("sandbox_aero.experiments")

    assert experiments_package.__all__ == EXPECTED_PUBLIC_API
    for symbol in EXPECTED_STOPPING_COMPARISON_API:
        assert symbol in experiments_package.__all__


def test_experiments_all_contains_public_reference_comparison_entry_points():
    experiments_package = importlib.import_module("sandbox_aero.experiments")

    for symbol in EXPECTED_REFERENCE_COMPARISON_API:
        assert symbol in experiments_package.__all__


def test_experiments_all_excludes_private_helpers_and_validation_details():
    experiments_package = importlib.import_module("sandbox_aero.experiments")

    assert all(not symbol.startswith("_") for symbol in experiments_package.__all__)
    assert "REQUIRED_BATCH_PROGRESS_COLUMNS" not in experiments_package.__all__
    assert "REQUIRED_SAMPLE_RESULT_COLUMNS" not in experiments_package.__all__
    for symbol in PRIVATE_REFERENCE_HELPERS:
        assert symbol not in experiments_package.__all__


def test_reexported_symbols_match_internal_definitions():
    experiments_package = importlib.import_module("sandbox_aero.experiments")

    for symbol in EXPECTED_BATCH_EXECUTION_API:
        assert getattr(experiments_package, symbol) is getattr(batch_execution, symbol)
    for symbol in EXPECTED_STOPPING_COMPARISON_API:
        assert getattr(experiments_package, symbol) is getattr(stopping_comparison, symbol)
    for symbol in EXPECTED_REFERENCE_COMPARISON_API:
        assert getattr(experiments_package, symbol) is getattr(reference_comparison, symbol)


def test_public_comparison_apis_can_be_imported_from_package_root_for_cli_use():
    experiments_package = importlib.import_module("sandbox_aero.experiments")

    assert (
        experiments_package.build_stopping_comparison
        is stopping_comparison.build_stopping_comparison
    )
    assert (
        experiments_package.StoppingComparisonResult is stopping_comparison.StoppingComparisonResult
    )
    assert (
        experiments_package.build_reference_comparison
        is reference_comparison.build_reference_comparison
    )
    assert (
        experiments_package.ReferenceComparisonResult
        is reference_comparison.ReferenceComparisonResult
    )
    assert callable(experiments_package.build_stopping_comparison)
    assert callable(experiments_package.build_reference_comparison)


def test_importing_experiments_package_is_side_effect_free(capsys, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    calls = []

    def fail_if_sampling_runs(*_args, **_kwargs):
        calls.append("sampling")
        raise AssertionError("public import must not generate sampling plans")

    def fail_if_batch_execution_runs(*_args, **_kwargs):
        calls.append("batch_execution")
        raise AssertionError("public import must not execute campaign batches")

    def fail_if_scenario_runs(*_args, **_kwargs):
        calls.append("scenario")
        raise AssertionError("public import must not execute scenarios")

    monkeypatch.setattr(stopping_comparison, "generate_sampling_plan", fail_if_sampling_runs)
    monkeypatch.setattr(
        stopping_comparison,
        "execute_sampling_plan_in_batches",
        fail_if_batch_execution_runs,
    )
    monkeypatch.setattr(reference_comparison, "generate_sampling_plan", fail_if_sampling_runs)
    monkeypatch.setattr(
        reference_comparison,
        "execute_sampling_plan_in_batches",
        fail_if_batch_execution_runs,
    )
    monkeypatch.setattr(batch_execution, "run_route_scenario", fail_if_scenario_runs)
    sys.modules.pop("sandbox_aero.experiments", None)
    sys.modules.pop("sandbox_aero.cli", None)

    experiments_package = importlib.import_module("sandbox_aero.experiments")
    captured = capsys.readouterr()

    assert experiments_package.__all__ == EXPECTED_PUBLIC_API
    assert "sandbox_aero.cli" not in sys.modules
    assert calls == []
    assert captured.out == ""
    assert captured.err == ""
    assert list(tmp_path.iterdir()) == []
