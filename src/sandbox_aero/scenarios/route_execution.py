"""Adapt identified campaign inputs to the unchanged synthetic route scenario."""

from collections.abc import Callable
from dataclasses import dataclass

from sandbox_aero.experiments.procedure_execution import Observation, SampleInput
from sandbox_aero.scenarios.route_scenario import (
    DEFAULT_ROUTE_DISTANCE_NM,
    RouteScenarioInput,
    RouteScenarioResult,
    run_route_scenario,
)


@dataclass(frozen=True)
class RoutePayload:
    """Flight fields owned by the route adapter, not the campaign core."""

    altitude_ft: float
    speed_kt: float
    route_distance_nm: float = DEFAULT_ROUTE_DISTANCE_NM

    def __post_init__(self) -> None:
        RouteScenarioInput(
            altitude_ft=self.altitude_ft,
            speed_kt=self.speed_kt,
            route_distance_nm=self.route_distance_nm,
        )


def execute_route_sample(
    sample: SampleInput[RoutePayload],
) -> Observation[RoutePayload, RouteScenarioResult]:
    """Execute one input with its persisted seed; retain all native diagnostics."""
    return execute_composed_route_sample(sample, scenario=run_route_scenario)


def execute_composed_route_sample(
    sample: SampleInput[RoutePayload],
    *,
    scenario: Callable[[RouteScenarioInput], RouteScenarioResult],
) -> Observation[RoutePayload, RouteScenarioResult]:
    """Adapt a researcher-composed route callable without changing the runner."""
    payload = sample.payload
    result = scenario(
        RouteScenarioInput(
            altitude_ft=payload.altitude_ft,
            speed_kt=payload.speed_kt,
            route_distance_nm=payload.route_distance_nm,
            seed=sample.seed,
        )
    )
    return Observation(sample=sample, response=result.fuel_consumed, diagnostics=result)
