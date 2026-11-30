"""Long-tail condition (``heavy_tail``, A3 U03): rare strong headwind mixed into the nominal
wind.

Each execution has an event with probability ``event_probability``. With an event the
wind is drawn from ``event_wind``; otherwise it is the nominal base wind. The event
indicator and the event wind both come from the mixture stream, one pair per sample,
drawn even without an event so that stream alignment never depends on outcomes.
"""

from dataclasses import dataclass
from math import isfinite

from sandbox_aero.models.stochastic import (
    ResidualNoiseConfig,
    WindModelConfig,
    sample_wind_component_kt,
)
from sandbox_aero.study.conditions import ConditionDraws, draw_base_noise, draw_base_wind
from sandbox_aero.study.streams import MIXTURE_EVENT_COMPONENT, SeedStreams

DEFAULT_EVENT_PROBABILITY = 0.05
DEFAULT_EVENT_WIND = WindModelConfig(
    mean_wind_component_kt=-200.0, standard_deviation_wind_component_kt=30.0
)


@dataclass(frozen=True)
class HeavyTailCondition:
    event_probability: float = DEFAULT_EVENT_PROBABILITY
    event_wind: WindModelConfig = DEFAULT_EVENT_WIND
    wind: WindModelConfig = WindModelConfig()
    noise: ResidualNoiseConfig = ResidualNoiseConfig()

    def __post_init__(self) -> None:
        p = self.event_probability
        if isinstance(p, bool) or not isinstance(p, int | float) or not isfinite(p):
            raise ValueError("event_probability must be a finite number")
        if not 0 <= p <= 1:
            raise ValueError("event_probability must be between 0 and 1")

    def draw(self, streams: SeedStreams, count: int) -> ConditionDraws:
        base_wind = draw_base_wind(streams, count, self.wind)
        rng = streams.generator(MIXTURE_EVENT_COMPONENT)
        winds, diagnostics = [], []
        for base in base_wind:
            event = float(rng.random()) < self.event_probability
            event_wind = sample_wind_component_kt(rng, self.event_wind)
            winds.append(event_wind if event else base)
            diagnostics.append({"mixture_event": event, "base_wind_component_kt": base})
        return ConditionDraws(
            tuple(winds), tuple(draw_base_noise(streams, count, self.noise)), tuple(diagnostics)
        )
