"""Seed stream source: one PCG64 generator per spawn key (A3 U08).

Campaign keys are ``(purpose, condition, campaign, component)``; reference keys are
``(purpose, condition, component)``. Every key yields an independent stream.
"""

from collections.abc import Iterable
from dataclasses import dataclass

import numpy as np

INPUTS_COMPONENT = 0
WIND_COMPONENT = 1
NOISE_COMPONENT = 2
MIXTURE_EVENT_COMPONENT = 3
DAY_FACTOR_COMPONENT = 4
COMPONENTS = {
    "inputs": INPUTS_COMPONENT,
    "wind": WIND_COMPONENT,
    "noise": NOISE_COMPONENT,
    "mixture_event": MIXTURE_EVENT_COMPONENT,
    "day_factor": DAY_FACTOR_COMPONENT,
}


@dataclass(frozen=True)
class SeedStreams:
    master_seed: int
    prefix: tuple[int, ...]

    def __post_init__(self) -> None:
        values = (self.master_seed, *self.prefix)
        if not self.prefix or any(
            isinstance(v, bool) or not isinstance(v, int) or v < 0 for v in values
        ):
            raise ValueError("master_seed and a nonempty prefix must be non-negative integers")

    def key(self, component: int) -> tuple[int, ...]:
        return (*self.prefix, component)

    def generator(self, component: int) -> np.random.Generator:
        return np.random.default_rng(
            np.random.SeedSequence(self.master_seed, spawn_key=self.key(component))
        )


def assert_distinct_streams(master_seed: int, keys: Iterable[tuple[int, ...]]) -> int:
    """Reject duplicate keys or initial states before any execution; return the count."""
    keys = list(keys)
    if len(set(keys)) != len(keys):
        raise ValueError("duplicate stream keys")
    states = {
        tuple(np.random.SeedSequence(master_seed, spawn_key=key).generate_state(4)) for key in keys
    }
    if len(states) != len(keys):
        raise ValueError("stream initial states collide")
    return len(keys)
