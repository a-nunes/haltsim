"""Dependence condition (A3 U03): a day factor shared by blocks of consecutive executions.

The factor is centered lognormal, ``exp(N(0, sigma) - sigma**2 / 2)``, constant in
``block = (sample_id - 1) // block_size`` and drawn once per block from the day-factor
stream. It multiplies the nominal noise factor.
"""

from dataclasses import dataclass
from math import ceil

from sandbox_aero.models.stochastic import (
    ResidualNoiseConfig,
    WindModelConfig,
    calculate_lognormal_noise_factor,
)
from sandbox_aero.study.conditions import ConditionDraws, draw_base_noise, draw_base_wind
from sandbox_aero.study.streams import DAY_FACTOR_COMPONENT, SeedStreams

DEFAULT_DAY_FACTOR = ResidualNoiseConfig(sigma_noise=0.05)
DEFAULT_BLOCK_SIZE = 25


@dataclass(frozen=True)
class DayFactorCondition:
    day_factor: ResidualNoiseConfig = DEFAULT_DAY_FACTOR
    block_size: int = DEFAULT_BLOCK_SIZE
    wind: WindModelConfig = WindModelConfig()
    noise: ResidualNoiseConfig = ResidualNoiseConfig()

    def __post_init__(self) -> None:
        size = self.block_size
        if isinstance(size, bool) or not isinstance(size, int) or size < 1:
            raise ValueError("block_size must be a positive integer")

    def draw(self, streams: SeedStreams, count: int) -> ConditionDraws:
        base_noise = draw_base_noise(streams, count, self.noise)
        rng = streams.generator(DAY_FACTOR_COMPONENT)
        factors = [
            calculate_lognormal_noise_factor(rng, self.day_factor)
            for _ in range(ceil(count / self.block_size))
        ]
        noise, diagnostics = [], []
        for index, base in enumerate(base_noise):
            block = index // self.block_size
            noise.append(base * factors[block])
            diagnostics.append(
                {"day_block": block, "day_factor": factors[block], "base_noise_factor": base}
            )
        return ConditionDraws(
            tuple(draw_base_wind(streams, count, self.wind)), tuple(noise), tuple(diagnostics)
        )
