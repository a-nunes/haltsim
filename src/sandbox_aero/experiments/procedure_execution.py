"""Domain-neutral values and boundaries for identified campaign execution."""

from collections.abc import Callable
from dataclasses import dataclass
from math import isfinite
from typing import Protocol


@dataclass(frozen=True)
class SampleInput[T]:
    """One identified, seeded input with a scenario-specific payload."""

    campaign_id: int
    campaign_seed: int
    sample_id: int
    seed: int
    payload: T

    def __post_init__(self) -> None:
        for name in ("campaign_id", "campaign_seed", "sample_id", "seed"):
            value = getattr(self, name)
            minimum = 1 if name in ("campaign_id", "sample_id") else 0
            if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
                raise ValueError(f"{name} must be an integer >= {minimum}")


@dataclass(frozen=True)
class Observation[T, D]:
    """Finite scalar response retaining its input identity and typed diagnostics."""

    sample: SampleInput[T]
    response: float
    diagnostics: D

    def __post_init__(self) -> None:
        if not isinstance(self.sample, SampleInput):
            raise ValueError("sample must be a SampleInput")
        if not isfinite(self.response):
            raise ValueError("response must be finite")


class SampleSource[T](Protocol):
    """Ordered source; each campaign/procedure execution owns its cursor."""

    @property
    def remaining(self) -> int:
        """Number of available inputs, not simulated responses."""
        ...

    def take(self, count: int) -> tuple[SampleInput[T], ...]:
        """Consume an entire positive request, or fail without advancing."""
        ...


type ScenarioExecutor[T, D] = Callable[[SampleInput[T]], Observation[T, D]]
