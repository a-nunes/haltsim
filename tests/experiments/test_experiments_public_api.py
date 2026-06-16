import importlib
import sys

import sandbox_aero.experiments.batch_execution as batch_execution
from sandbox_aero.experiments import (
    BatchExecutionConfig,
    BatchExecutionEvidence,
    execute_sampling_plan_in_batches,
)

EXPECTED_PUBLIC_API = (
    "BatchExecutionConfig",
    "BatchExecutionEvidence",
    "execute_sampling_plan_in_batches",
)


def test_public_experiments_imports_succeed():
    assert BatchExecutionConfig is batch_execution.BatchExecutionConfig
    assert BatchExecutionEvidence is batch_execution.BatchExecutionEvidence
    assert execute_sampling_plan_in_batches is batch_execution.execute_sampling_plan_in_batches


def test_experiments_all_contains_only_public_batch_execution_contracts():
    experiments_package = importlib.import_module("sandbox_aero.experiments")

    assert experiments_package.__all__ == EXPECTED_PUBLIC_API


def test_reexported_symbols_match_internal_definitions():
    experiments_package = importlib.import_module("sandbox_aero.experiments")

    assert experiments_package.BatchExecutionConfig is batch_execution.BatchExecutionConfig
    assert experiments_package.BatchExecutionEvidence is batch_execution.BatchExecutionEvidence
    assert (
        experiments_package.execute_sampling_plan_in_batches
        is batch_execution.execute_sampling_plan_in_batches
    )


def test_importing_experiments_package_is_side_effect_free(capsys, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    sys.modules.pop("sandbox_aero.experiments", None)
    sys.modules.pop("sandbox_aero.experiments.batch_execution", None)

    experiments_package = importlib.import_module("sandbox_aero.experiments")
    captured = capsys.readouterr()

    assert experiments_package.__all__ == EXPECTED_PUBLIC_API
    assert captured.out == ""
    assert captured.err == ""
    assert list(tmp_path.iterdir()) == []
