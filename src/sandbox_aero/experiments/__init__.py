"""Experiment orchestration for the Sandbox Aero campaigns."""

from sandbox_aero.experiments.batch_execution import (
    BatchExecutionConfig,
    BatchExecutionEvidence,
    execute_sampling_plan_in_batches,
)
from sandbox_aero.experiments.stopping_comparison import (
    BATCH_HISTORY_COLUMNS,
    DEFAULT_BATCH_SIZE,
    DEFAULT_COMPARISON_SAMPLING_METHODS,
    DEFAULT_COMPARISON_SEED,
    DEFAULT_COMPARISON_STOPPING_METHODS,
    DEFAULT_EVALUATION_MODES,
    EVALUATION_MODE_OPERATIONAL_STOP,
    EVALUATION_MODE_REPLAY,
    FINAL_COMPARISON_COLUMNS,
    REFERENCE_COMPARISON_COLUMNS,
    SUPPORTED_EVALUATION_MODES,
    StoppingComparisonResult,
    build_batch_history,
    build_default_stopping_configs,
    build_final_comparison_table,
    build_stopping_comparison,
)

__all__ = (
    "BatchExecutionConfig",
    "BatchExecutionEvidence",
    "execute_sampling_plan_in_batches",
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
