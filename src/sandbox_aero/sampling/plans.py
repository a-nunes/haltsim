"""Sampling plan domain for campaign-level experiments."""

from collections.abc import Mapping
from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Protocol

import numpy as np
import pandas as pd
from scipy.stats import qmc

SamplingMethod = str

DEFAULT_ALTITUDE_RANGE_LOWER_FT = 10_000.0
DEFAULT_ALTITUDE_RANGE_UPPER_FT = 35_000.0
DEFAULT_SPEED_RANGE_LOWER_KT = 350.0
DEFAULT_SPEED_RANGE_UPPER_KT = 550.0
NORMALIZED_SAMPLE_DIMENSIONS = 2
SAMPLE_SEED_MIN = 0
SAMPLE_SEED_MAX_EXCLUSIVE = np.iinfo(np.int32).max
SAMPLING_PLAN_COLUMNS = [
    "sampling_method",
    "sample_id",
    "altitude_ft",
    "speed_kt",
    "seed",
]


@dataclass(frozen=True)
class SamplingRange:
    """Continuous lower/upper bounds for one sampled variable."""

    lower: float
    upper: float

    def __post_init__(self) -> None:
        """Validate finite, ordered range bounds."""
        if not np.isfinite(self.lower):
            raise ValueError("lower must be finite")
        if not np.isfinite(self.upper):
            raise ValueError("upper must be finite")
        if self.upper <= self.lower:
            raise ValueError("upper must be greater than lower")


class PointGenerator(Protocol):
    """Sampling-method port: ``count`` points in the unit hypercube from ``rng``."""

    def __call__(
        self, count: int, rng: np.random.Generator, dimensions: int = NORMALIZED_SAMPLE_DIMENSIONS
    ) -> np.ndarray: ...


def monte_carlo_points(
    count: int, rng: np.random.Generator, dimensions: int = NORMALIZED_SAMPLE_DIMENSIONS
) -> np.ndarray:
    """Independent uniform points; any prefix is itself an MC sample."""
    return rng.random((count, dimensions))


def latin_hypercube_points(
    count: int, rng: np.random.Generator, dimensions: int = NORMALIZED_SAMPLE_DIMENSIONS
) -> np.ndarray:
    """Latin hypercube for the whole plan; a prefix of the plan is not itself an LHS."""
    return qmc.LatinHypercube(d=dimensions, rng=rng).random(n=count)


# A new sampling method is one adapter function plus one explicit entry here.
SAMPLING_METHODS: Mapping[SamplingMethod, PointGenerator] = MappingProxyType(
    {"lhs": latin_hypercube_points, "mc": monte_carlo_points}
)
SUPPORTED_SAMPLING_METHODS = frozenset(SAMPLING_METHODS)


DEFAULT_ALTITUDE_RANGE = SamplingRange(
    DEFAULT_ALTITUDE_RANGE_LOWER_FT,
    DEFAULT_ALTITUDE_RANGE_UPPER_FT,
)
DEFAULT_SPEED_RANGE = SamplingRange(
    DEFAULT_SPEED_RANGE_LOWER_KT,
    DEFAULT_SPEED_RANGE_UPPER_KT,
)


def _validate_seed(seed: int) -> None:
    try:
        np.random.default_rng(seed)
    except ValueError as exc:
        raise ValueError("seed must be accepted by NumPy RNG") from exc


@dataclass(frozen=True)
class SamplingPlanConfig:
    """Configuration for a reproducible plan from one registered sampling method."""

    sampling_method: SamplingMethod
    sample_count: int
    seed: int
    altitude_range: SamplingRange = field(default=DEFAULT_ALTITUDE_RANGE)
    speed_range: SamplingRange = field(default=DEFAULT_SPEED_RANGE)

    def __post_init__(self) -> None:
        """Validate method, sample count, seed, and range contracts."""
        if self.sampling_method not in SUPPORTED_SAMPLING_METHODS:
            supported_methods = ", ".join(sorted(SUPPORTED_SAMPLING_METHODS))
            raise ValueError(f"sampling_method must be one of: {supported_methods}")
        if isinstance(self.sample_count, bool) or not isinstance(self.sample_count, int):
            raise ValueError("sample_count must be an integer")
        if self.sample_count <= 0:
            raise ValueError("sample_count must be positive")
        if isinstance(self.seed, bool) or not isinstance(self.seed, int):
            raise ValueError("seed must be an integer")
        _validate_seed(self.seed)
        if not isinstance(self.altitude_range, SamplingRange):
            raise ValueError("altitude_range must be a SamplingRange")
        if not isinstance(self.speed_range, SamplingRange):
            raise ValueError("speed_range must be a SamplingRange")


def generate_sampling_plan(config: SamplingPlanConfig) -> pd.DataFrame:
    """Generate a deterministic in-memory sampling plan from ``config``."""
    rng = np.random.default_rng(config.seed)
    normalized_points = SAMPLING_METHODS[config.sampling_method](config.sample_count, rng)
    sample_seeds = _generate_sample_seeds(config.sample_count, rng)

    return pd.DataFrame(
        {
            "sampling_method": config.sampling_method,
            "sample_id": np.arange(1, config.sample_count + 1, dtype=np.int64),
            "altitude_ft": scale_to_range(normalized_points[:, 0], config.altitude_range),
            "speed_kt": scale_to_range(normalized_points[:, 1], config.speed_range),
            "seed": sample_seeds,
        },
        columns=SAMPLING_PLAN_COLUMNS,
    )


def scale_to_range(normalized_values: np.ndarray, sampling_range: SamplingRange) -> np.ndarray:
    width = sampling_range.upper - sampling_range.lower
    return sampling_range.lower + normalized_values * width


def _generate_sample_seeds(sample_count: int, rng: np.random.Generator) -> np.ndarray:
    return rng.integers(
        SAMPLE_SEED_MIN,
        SAMPLE_SEED_MAX_EXCLUSIVE,
        size=sample_count,
        dtype=np.int64,
    )
