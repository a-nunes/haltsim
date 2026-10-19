"""Shared contracts for acquisition, native output and independent procedures."""

from collections.abc import Sequence
from dataclasses import dataclass
from math import isfinite
from typing import Protocol

from sandbox_aero.experiments.procedure_execution import Observation


@dataclass(frozen=True)
class AcquisitionRequest:
    """Additional observations required before the next procedure decision."""

    count: int
    phase: str
    allow_partial: bool = False

    def __post_init__(self) -> None:
        _validate_positive_integer("count", self.count)
        if not isinstance(self.phase, str) or not self.phase.strip():
            raise ValueError("phase must be a nonempty string")
        if not isinstance(self.allow_partial, bool):
            raise ValueError("allow_partial must be a boolean")


@dataclass(frozen=True)
class ProcedureOutcome:
    """Native output; no common interval is imposed on other procedures."""

    sample_count: int
    estimate: float | None
    interval: tuple[float, float] | None
    definition: str
    stop_reason: str | None

    def __post_init__(self) -> None:
        if (
            isinstance(self.sample_count, bool)
            or not isinstance(self.sample_count, int)
            or self.sample_count < 0
        ):
            raise ValueError("sample_count must be a non-negative integer")
        if not isinstance(self.definition, str) or not self.definition.strip():
            raise ValueError("definition must be a nonempty string")
        if self.estimate is not None and not isfinite(self.estimate):
            raise ValueError("estimate must be finite when available")
        if self.interval is not None:
            if len(self.interval) != 2 or not all(isfinite(value) for value in self.interval):
                raise ValueError("interval must contain two finite bounds")
            if self.interval[0] > self.interval[1]:
                raise ValueError("interval bounds must be ordered")
        if self.stop_reason is not None and (
            not isinstance(self.stop_reason, str) or not self.stop_reason.strip()
        ):
            raise ValueError("stop_reason must be nonempty when available")


class Procedure(Protocol):
    """One local procedure instance per campaign, with no IO or scenario calls."""

    def start(self) -> AcquisitionRequest | ProcedureOutcome: ...

    def receive(
        self, observations: Sequence[Observation]
    ) -> AcquisitionRequest | ProcedureOutcome: ...

    def snapshot(self) -> ProcedureOutcome:
        """Available native output, including when interrupted operationally."""
        ...


def _validate_positive_integer(name: str, value: int) -> None:
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ValueError(f"{name} must be a positive integer")
