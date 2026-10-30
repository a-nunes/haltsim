"""Synthetic radar-detection scenario: one target point, no random component."""

from dataclasses import dataclass
from math import isfinite

from sandbox_aero.models.radar import RadarModelConfig, calculate_detection_range_nm


@dataclass(frozen=True)
class RadarScenarioInput:
    altitude_ft: float
    speed_kt: float
    rcs_m2: float

    def __post_init__(self) -> None:
        for name in ("altitude_ft", "speed_kt", "rcs_m2"):
            value = getattr(self, name)
            if not isfinite(value) or value <= 0.0:
                raise ValueError(f"{name} must be positive and finite")


@dataclass(frozen=True)
class RadarScenarioResult:
    scenario_input: RadarScenarioInput
    detection_range_nm: float


def run_radar_scenario(
    scenario_input: RadarScenarioInput, config: RadarModelConfig
) -> RadarScenarioResult:
    return RadarScenarioResult(
        scenario_input,
        calculate_detection_range_nm(scenario_input.altitude_ft, scenario_input.rcs_m2, config),
    )
