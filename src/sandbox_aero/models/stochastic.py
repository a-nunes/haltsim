"""Stochastic wind and residual-noise helpers for synthetic models."""

from dataclasses import dataclass
from math import exp, isfinite

import numpy as np


@dataclass(frozen=True)
class WindModelConfig:
    """Configuration for the route-aligned synthetic wind component."""

    mean_wind_component_kt: float = 0.0
    standard_deviation_wind_component_kt: float = 20.0

    def __post_init__(self) -> None:
        if not isfinite(self.mean_wind_component_kt):
            raise ValueError("mean_wind_component_kt must be finite")
        if not isfinite(self.standard_deviation_wind_component_kt):
            raise ValueError("standard_deviation_wind_component_kt must be finite")
        if self.standard_deviation_wind_component_kt < 0.0:
            raise ValueError("standard_deviation_wind_component_kt must be non-negative")


@dataclass(frozen=True)
class ResidualNoiseConfig:
    """Configuration for centered multiplicative lognormal residual noise."""

    sigma_noise: float = 0.03

    def __post_init__(self) -> None:
        if not isfinite(self.sigma_noise):
            raise ValueError("sigma_noise must be finite")
        if self.sigma_noise <= 0.0:
            raise ValueError("sigma_noise must be positive")


def sample_wind_component_kt(
    rng: np.random.Generator,
    config: WindModelConfig = WindModelConfig(),
) -> float:
    """Sample one route-aligned wind component in knots from explicit RNG state."""
    return float(
        rng.normal(
            loc=config.mean_wind_component_kt,
            scale=config.standard_deviation_wind_component_kt,
        )
    )


def calculate_lognormal_noise_factor(
    rng: np.random.Generator,
    config: ResidualNoiseConfig = ResidualNoiseConfig(),
) -> float:
    """Sample one centered positive lognormal residual-noise factor."""
    epsilon = float(rng.normal(loc=0.0, scale=config.sigma_noise))
    return exp(epsilon - 0.5 * config.sigma_noise**2)


__all__ = (
    "ResidualNoiseConfig",
    "WindModelConfig",
    "calculate_lognormal_noise_factor",
    "sample_wind_component_kt",
)
