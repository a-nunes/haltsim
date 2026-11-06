"""Air-engagement adapter of the scenario port (scenario 02).

Each sample carries its draws in the payload, so all methods of a campaign observe the
same outputs for the same ``sample_id``. The nominal is the only condition of this
scenario, so the adapter owns its draws and ignores the condition.
"""

from collections.abc import Mapping
from dataclasses import asdict, dataclass
from typing import Any, ClassVar

from sandbox_aero.experiments.procedure_execution import Observation, SampleInput
from sandbox_aero.models.engagement import EngagementModelConfig
from sandbox_aero.sampling.plans import SAMPLING_METHODS, SamplingRange, scale_to_range
from sandbox_aero.scenarios.engagement_scenario import (
    EngagementScenarioInput,
    run_engagement_scenario,
)
from sandbox_aero.study.conditions import Condition
from sandbox_aero.study.streams import (
    ENGAGEMENT_COMPONENTS,
    EXTRA_TIME_COMPONENT,
    FIRST_MISS_COMPONENT,
    INPUTS_COMPONENT,
    SHOT_OUTCOME_COMPONENT,
    SeedStreams,
)

ENGAGEMENT_RESPONSES = frozenset({"first_miss_m", "time_to_kill_s"})


@dataclass(frozen=True)
class EngagementScenario:
    kind: ClassVar[str] = "engagement"
    components: ClassVar[Mapping[str, int]] = ENGAGEMENT_COMPONENTS
    label: str
    altitude_range: SamplingRange
    speed_range: SamplingRange
    sampling_method: str
    response: str = "first_miss_m"
    model: EngagementModelConfig = EngagementModelConfig()

    def __post_init__(self) -> None:
        if self.sampling_method not in SAMPLING_METHODS:
            raise ValueError(f"sampling_method must be one of {sorted(SAMPLING_METHODS)}")
        if self.response not in ENGAGEMENT_RESPONSES:
            raise ValueError(f"response must be one of {sorted(ENGAGEMENT_RESPONSES)}")

    def build_samples(
        self,
        *,
        condition: Condition | None,
        streams: SeedStreams,
        count: int,
        campaign_id: int,
        campaign_seed: int,
    ) -> tuple[SampleInput[EngagementScenarioInput], ...]:
        points = SAMPLING_METHODS[self.sampling_method](count, streams.generator(INPUTS_COMPONENT))
        altitude = scale_to_range(points[:, 0], self.altitude_range)
        speed = scale_to_range(points[:, 1], self.speed_range)
        miss = streams.generator(FIRST_MISS_COMPONENT).random(count)
        outcome = streams.generator(SHOT_OUTCOME_COMPONENT).random(count)
        extra_time = streams.generator(EXTRA_TIME_COMPONENT).random(count)
        return tuple(
            SampleInput(
                campaign_id,
                campaign_seed,
                index + 1,
                campaign_seed,
                EngagementScenarioInput(
                    float(altitude[index]),
                    float(speed[index]),
                    float(miss[index]),
                    float(outcome[index]),
                    float(extra_time[index]),
                ),
            )
            for index in range(count)
        )

    def execute(
        self, sample: SampleInput[EngagementScenarioInput]
    ) -> Observation[EngagementScenarioInput, dict[str, Any]]:
        result = run_engagement_scenario(sample.payload, self.model)
        diagnostics = asdict(result)
        diagnostics.pop("scenario_input")
        return Observation(sample, diagnostics[self.response], diagnostics)

    def reference_row(self, sample: SampleInput, observation: Observation) -> dict[str, Any]:
        payload = sample.payload
        return {
            "altitude_ft": payload.altitude_ft,
            "speed_kt": payload.speed_kt,
            **observation.diagnostics,
        }

    def doe_columns(self, payload: EngagementScenarioInput) -> dict[str, float]:
        return {"altitude": payload.altitude_ft, "speed": payload.speed_kt}
