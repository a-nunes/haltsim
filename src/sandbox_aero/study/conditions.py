"""Condition port: wind and noise factor for each ``sample_id`` of one campaign.

The port covers only the random components that the route scenario exposes. Index
``i`` of every tuple belongs to ``sample_id = i + 1``. Adapters draw each component
from its own stream in sample order, so any prefix of a longer draw is identical:
values depend only on the stream prefix and on ``sample_id``.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Protocol

from sandbox_aero.models.stochastic import (
    ResidualNoiseConfig,
    WindModelConfig,
    calculate_lognormal_noise_factor,
    sample_wind_component_kt,
)
from sandbox_aero.study.streams import NOISE_COMPONENT, WIND_COMPONENT, SeedStreams

type SampleDiagnostics = Mapping[str, float | int | bool]


@dataclass(frozen=True)
class ConditionDraws:
    wind_component_kt: tuple[float, ...]
    noise_factor: tuple[float, ...]
    diagnostics: tuple[SampleDiagnostics, ...]

    def __post_init__(self) -> None:
        sizes = {len(self.wind_component_kt), len(self.noise_factor), len(self.diagnostics)}
        if len(sizes) != 1:
            raise ValueError("condition draws must have one value per sample")


class Condition(Protocol):
    def draw(self, streams: SeedStreams, count: int) -> ConditionDraws: ...


def draw_base_wind(streams: SeedStreams, count: int, config: WindModelConfig) -> list[float]:
    """Base wind always comes from the wind stream, so it never shifts across conditions."""
    _validate_count(count)
    rng = streams.generator(WIND_COMPONENT)
    return [sample_wind_component_kt(rng, config) for _ in range(count)]


def draw_base_noise(streams: SeedStreams, count: int, config: ResidualNoiseConfig) -> list[float]:
    _validate_count(count)
    rng = streams.generator(NOISE_COMPONENT)
    return [calculate_lognormal_noise_factor(rng, config) for _ in range(count)]


@dataclass(frozen=True)
class NominalCondition:
    """A3 U02: wind N(0, 20) kt and centered lognormal noise with sigma 0.03."""

    wind: WindModelConfig = WindModelConfig()
    noise: ResidualNoiseConfig = ResidualNoiseConfig()

    def draw(self, streams: SeedStreams, count: int) -> ConditionDraws:
        return ConditionDraws(
            tuple(draw_base_wind(streams, count, self.wind)),
            tuple(draw_base_noise(streams, count, self.noise)),
            ({},) * count,
        )


def _validate_count(count: int) -> None:
    if isinstance(count, bool) or not isinstance(count, int) or count < 1:
        raise ValueError("count must be a positive integer")
