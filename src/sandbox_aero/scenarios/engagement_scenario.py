"""Synthetic air-engagement scenario: one input point and its uniform draws, both outputs."""

from dataclasses import dataclass
from math import isfinite

from sandbox_aero.models.engagement import (
    EngagementModelConfig,
    calculate_first_miss_m,
    calculate_time_to_kill_s,
    select_shot_outcome,
)


@dataclass(frozen=True)
class EngagementScenarioInput:
    altitude_ft: float
    speed_kt: float
    miss_draw: float
    outcome_draw: float
    extra_time_draw: float

    def __post_init__(self) -> None:
        for name in ("altitude_ft", "speed_kt"):
            value = getattr(self, name)
            if not isfinite(value) or value <= 0.0:
                raise ValueError(f"{name} must be positive and finite")
        for name in ("miss_draw", "outcome_draw", "extra_time_draw"):
            if not 0.0 <= getattr(self, name) < 1.0:
                raise ValueError(f"{name} must be in [0, 1)")


@dataclass(frozen=True)
class EngagementScenarioResult:
    scenario_input: EngagementScenarioInput
    first_miss_m: float
    time_to_kill_s: float
    shots: int
    target_killed: bool


def run_engagement_scenario(
    scenario_input: EngagementScenarioInput, config: EngagementModelConfig
) -> EngagementScenarioResult:
    altitude_ft, speed_kt = scenario_input.altitude_ft, scenario_input.speed_kt
    outcome = select_shot_outcome(scenario_input.outcome_draw, config)
    return EngagementScenarioResult(
        scenario_input=scenario_input,
        first_miss_m=calculate_first_miss_m(
            altitude_ft, speed_kt, scenario_input.miss_draw, config
        ),
        time_to_kill_s=calculate_time_to_kill_s(
            altitude_ft, speed_kt, outcome, scenario_input.extra_time_draw, config
        ),
        shots=outcome.shots,
        target_killed=outcome.target_killed,
    )
