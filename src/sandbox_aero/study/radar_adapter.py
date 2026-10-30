"""Radar-detection adapter of the scenario port (scenario 03): three inputs, no noise."""

from collections.abc import Mapping
from dataclasses import asdict, dataclass
from typing import Any, ClassVar

from sandbox_aero.experiments.procedure_execution import Observation, SampleInput
from sandbox_aero.models.radar import RadarModelConfig
from sandbox_aero.sampling.plans import SAMPLING_METHODS, SamplingRange, scale_to_range
from sandbox_aero.scenarios.radar_scenario import RadarScenarioInput, run_radar_scenario
from sandbox_aero.study.conditions import Condition
from sandbox_aero.study.streams import INPUTS_COMPONENT, RADAR_COMPONENTS, SeedStreams

RADAR_INPUT_DIMENSIONS = 3


@dataclass(frozen=True)
class RadarScenario:
    kind: ClassVar[str] = "radar"
    components: ClassVar[Mapping[str, int]] = RADAR_COMPONENTS
    response: ClassVar[str] = "detection_range_nm"
    label: str
    altitude_range: SamplingRange
    speed_range: SamplingRange
    rcs_range: SamplingRange
    sampling_method: str
    model: RadarModelConfig = RadarModelConfig()

    def __post_init__(self) -> None:
        if self.sampling_method not in SAMPLING_METHODS:
            raise ValueError(f"sampling_method must be one of {sorted(SAMPLING_METHODS)}")

    def build_samples(
        self,
        *,
        condition: Condition | None,
        streams: SeedStreams,
        count: int,
        campaign_id: int,
        campaign_seed: int,
    ) -> tuple[SampleInput[RadarScenarioInput], ...]:
        points = SAMPLING_METHODS[self.sampling_method](
            count, streams.generator(INPUTS_COMPONENT), RADAR_INPUT_DIMENSIONS
        )
        altitude = scale_to_range(points[:, 0], self.altitude_range)
        speed = scale_to_range(points[:, 1], self.speed_range)
        rcs = scale_to_range(points[:, 2], self.rcs_range)
        return tuple(
            SampleInput(
                campaign_id,
                campaign_seed,
                index + 1,
                campaign_seed,
                RadarScenarioInput(float(altitude[index]), float(speed[index]), float(rcs[index])),
            )
            for index in range(count)
        )

    def execute(
        self, sample: SampleInput[RadarScenarioInput]
    ) -> Observation[RadarScenarioInput, dict[str, Any]]:
        result = run_radar_scenario(sample.payload, self.model)
        diagnostics = asdict(result)
        diagnostics.pop("scenario_input")
        return Observation(sample, diagnostics[self.response], diagnostics)

    def reference_row(self, sample: SampleInput, observation: Observation) -> dict[str, Any]:
        return {**asdict(sample.payload), **observation.diagnostics}

    def doe_columns(self, payload: RadarScenarioInput) -> dict[str, float]:
        return {"altitude": payload.altitude_ft, "speed": payload.speed_kt, "rcs": payload.rcs_m2}
