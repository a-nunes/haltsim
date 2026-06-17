"""Batch execution domain API for sampling-plan scenario runs."""

from dataclasses import dataclass

import pandas as pd

from sandbox_aero.scenarios import RouteScenarioInput, run_route_scenario

REQUIRED_SAMPLING_PLAN_COLUMNS = (
    "sampling_method",
    "sample_id",
    "altitude_ft",
    "speed_kt",
    "seed",
)
SAMPLE_RESULT_CORE_COLUMNS = (
    "sampling_method",
    "batch_id",
    "sample_id",
    "seed",
    "altitude_ft",
    "speed_kt",
    "fuel_consumed",
    "time_of_flight",
)
SAMPLE_RESULT_DIAGNOSTIC_COLUMNS = (
    "wind_component_kt",
    "noise_factor",
    "base_fuel_consumed",
    "ground_speed_kt",
    "lift_drag_ratio",
)
SAMPLE_RESULT_COLUMNS = SAMPLE_RESULT_CORE_COLUMNS + SAMPLE_RESULT_DIAGNOSTIC_COLUMNS
BATCH_PROGRESS_COLUMNS = (
    "batch_id",
    "planned_sample_count",
    "executed_sample_count",
    "cumulative_executed_sample_count",
    "status",
)
COMPLETED_BATCH_STATUS = "completed"


@dataclass(frozen=True)
class BatchExecutionConfig:
    """Configuration for ordered sampling-plan batch execution."""

    batch_size: int

    def __post_init__(self) -> None:
        """Validate the batch size contract."""
        if isinstance(self.batch_size, bool) or not isinstance(self.batch_size, int):
            raise ValueError("batch_size must be an integer")
        if self.batch_size <= 0:
            raise ValueError("batch_size must be greater than zero")


@dataclass(frozen=True)
class BatchExecutionEvidence:
    """In-memory tabular evidence returned by batch execution."""

    sample_results: pd.DataFrame
    batch_progress: pd.DataFrame


def execute_sampling_plan_in_batches(
    sampling_plan: pd.DataFrame,
    config: BatchExecutionConfig,
) -> BatchExecutionEvidence:
    """Execute a sampling plan in ordered batches and return in-memory evidence."""
    _validate_sampling_plan(sampling_plan)

    sample_result_rows: list[dict[str, object]] = []
    batch_progress_rows: list[dict[str, object]] = []
    cumulative_executed_sample_count = 0

    for batch_id, batch_plan in _iter_ordered_batches(sampling_plan, config.batch_size):
        executed_sample_count = 0

        for _, plan_row in batch_plan.iterrows():
            sample_result_rows.append(_execute_plan_row(plan_row, batch_id=batch_id))
            executed_sample_count += 1

        cumulative_executed_sample_count += executed_sample_count
        batch_progress_rows.append(
            {
                "batch_id": batch_id,
                "planned_sample_count": len(batch_plan),
                "executed_sample_count": executed_sample_count,
                "cumulative_executed_sample_count": cumulative_executed_sample_count,
                "status": COMPLETED_BATCH_STATUS,
            }
        )

    return BatchExecutionEvidence(
        sample_results=pd.DataFrame(sample_result_rows, columns=SAMPLE_RESULT_COLUMNS),
        batch_progress=pd.DataFrame(batch_progress_rows, columns=BATCH_PROGRESS_COLUMNS),
    )


def _validate_sampling_plan(sampling_plan: pd.DataFrame) -> None:
    if sampling_plan.empty:
        raise ValueError("sampling_plan must not be empty")

    missing_columns = [
        column for column in REQUIRED_SAMPLING_PLAN_COLUMNS if column not in sampling_plan.columns
    ]
    if missing_columns:
        missing_columns_text = ", ".join(missing_columns)
        raise ValueError(f"sampling_plan missing required columns: {missing_columns_text}")


def _iter_ordered_batches(
    sampling_plan: pd.DataFrame,
    batch_size: int,
):
    for start_index in range(0, len(sampling_plan), batch_size):
        batch_id = start_index // batch_size + 1
        yield batch_id, sampling_plan.iloc[start_index : start_index + batch_size]


def _execute_plan_row(plan_row: pd.Series, *, batch_id: int) -> dict[str, object]:
    scenario_input = RouteScenarioInput(
        altitude_ft=float(plan_row["altitude_ft"]),
        speed_kt=float(plan_row["speed_kt"]),
        seed=int(plan_row["seed"]),
    )
    scenario_result = run_route_scenario(scenario_input)

    return {
        "sampling_method": plan_row["sampling_method"],
        "batch_id": batch_id,
        "sample_id": plan_row["sample_id"],
        "seed": int(plan_row["seed"]),
        "altitude_ft": float(plan_row["altitude_ft"]),
        "speed_kt": float(plan_row["speed_kt"]),
        "fuel_consumed": scenario_result.fuel_consumed,
        "time_of_flight": scenario_result.time_of_flight_hours,
        "wind_component_kt": scenario_result.wind_component_kt,
        "noise_factor": scenario_result.noise_factor,
        "base_fuel_consumed": scenario_result.base_fuel_consumed,
        "ground_speed_kt": scenario_result.ground_speed_kt,
        "lift_drag_ratio": scenario_result.lift_drag_ratio,
    }


__all__ = (
    "BATCH_PROGRESS_COLUMNS",
    "BatchExecutionConfig",
    "BatchExecutionEvidence",
    "REQUIRED_SAMPLING_PLAN_COLUMNS",
    "SAMPLE_RESULT_COLUMNS",
    "SAMPLE_RESULT_CORE_COLUMNS",
    "SAMPLE_RESULT_DIAGNOSTIC_COLUMNS",
    "execute_sampling_plan_in_batches",
)
