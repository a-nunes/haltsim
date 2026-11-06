"""Route adapter of the scenario port: inputs of one condition and their deterministic executor.

Each sample carries its inputs and its condition draws in the payload. All methods of
a campaign share the same samples, so they observe identical inputs, wind, noise,
event and day factor for the same ``sample_id`` (pairing, A3 U09). The executor holds
no state between samples; replay over a recorded trajectory stays equivalent.
"""

from collections.abc import Mapping
from dataclasses import asdict, dataclass, field
from typing import Any, ClassVar

from sandbox_aero.experiments.procedure_execution import Observation, SampleInput
from sandbox_aero.sampling.plans import (
    DEFAULT_ALTITUDE_RANGE,
    DEFAULT_SPEED_RANGE,
    SAMPLING_METHODS,
    SamplingRange,
)
from sandbox_aero.scenarios.route_scenario import (
    DEFAULT_ROUTE_DISTANCE_NM,
    DEFAULT_SCENARIO_LABEL,
    RouteScenarioInput,
    run_composed_route_scenario,
)
from sandbox_aero.study.conditions import Condition
from sandbox_aero.study.streams import COMPONENTS, INPUTS_COMPONENT, SeedStreams


@dataclass(frozen=True)
class StudyScenario:
    kind: ClassVar[str] = "route"
    response: ClassVar[str] = "fuel_consumed"
    components: ClassVar[Mapping[str, int]] = COMPONENTS
    label: str = DEFAULT_SCENARIO_LABEL
    route_distance_nm: float = DEFAULT_ROUTE_DISTANCE_NM
    altitude_range: SamplingRange = DEFAULT_ALTITUDE_RANGE
    speed_range: SamplingRange = DEFAULT_SPEED_RANGE
    sampling_method: str = "mc"

    def __post_init__(self) -> None:
        if self.sampling_method not in SAMPLING_METHODS:
            raise ValueError(f"sampling_method must be one of {sorted(SAMPLING_METHODS)}")
        RouteScenarioInput(route_distance_nm=self.route_distance_nm)

    def build_samples(
        self,
        *,
        condition: Condition,
        streams: SeedStreams,
        count: int,
        campaign_id: int,
        campaign_seed: int,
    ) -> tuple[SampleInput["ConditionedRoutePayload"], ...]:
        return build_samples(
            scenario=self,
            condition=condition,
            streams=streams,
            count=count,
            campaign_id=campaign_id,
            campaign_seed=campaign_seed,
        )

    def execute(
        self, sample: SampleInput["ConditionedRoutePayload"]
    ) -> Observation["ConditionedRoutePayload", dict[str, float]]:
        return execute_conditioned_sample(sample)

    def reference_row(self, sample: SampleInput, observation: Observation) -> dict[str, Any]:
        payload = sample.payload
        return {
            "altitude_ft": payload.altitude_ft,
            "speed_kt": payload.speed_kt,
            **observation.diagnostics,
            **{f"condition_{name}": value for name, value in payload.condition.items()},
        }

    def doe_columns(self, payload: "ConditionedRoutePayload") -> dict[str, float]:
        return {"altitude": payload.altitude_ft, "speed": payload.speed_kt}


@dataclass(frozen=True)
class ConditionedRoutePayload:
    altitude_ft: float
    speed_kt: float
    route_distance_nm: float
    wind_component_kt: float
    noise_factor: float
    condition: Mapping[str, Any] = field(default_factory=dict)


def build_samples(
    *,
    scenario: StudyScenario,
    condition: Condition,
    streams: SeedStreams,
    count: int,
    campaign_id: int,
    campaign_seed: int,
) -> tuple[SampleInput[ConditionedRoutePayload], ...]:
    """Inputs come from the inputs stream through the sampling port (altitude, speed)."""
    points = SAMPLING_METHODS[scenario.sampling_method](count, streams.generator(INPUTS_COMPONENT))
    draws = condition.draw(streams, count)
    altitude, speed = scenario.altitude_range, scenario.speed_range
    return tuple(
        SampleInput(
            campaign_id,
            campaign_seed,
            index + 1,
            campaign_seed,  # compatibility only: the component streams control all draws
            ConditionedRoutePayload(
                float(altitude.lower + point[0] * (altitude.upper - altitude.lower)),
                float(speed.lower + point[1] * (speed.upper - speed.lower)),
                scenario.route_distance_nm,
                draws.wind_component_kt[index],
                draws.noise_factor[index],
                draws.diagnostics[index],
            ),
        )
        for index, point in enumerate(points)
    )


def execute_conditioned_sample(
    sample: SampleInput[ConditionedRoutePayload],
) -> Observation[ConditionedRoutePayload, dict[str, float]]:
    """One scenario call; diagnostics follow the pilot v2 export (no scenario_input)."""
    payload = sample.payload
    result = run_composed_route_scenario(
        RouteScenarioInput(
            route_distance_nm=payload.route_distance_nm,
            altitude_ft=payload.altitude_ft,
            speed_kt=payload.speed_kt,
            seed=sample.seed,
        ),
        wind_model=lambda _: payload.wind_component_kt,
        noise_model=lambda _: payload.noise_factor,
    )
    diagnostics = asdict(result)
    diagnostics.pop("scenario_input")
    return Observation(sample, result.fuel_consumed, diagnostics)
