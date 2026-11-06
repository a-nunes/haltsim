"""Scenario port: what the study needs from one scenario kind.

An adapter draws the samples of a campaign and executes one of them. ``response`` names
the diagnostic that the stopping criteria see. A new kind is one adapter plus one explicit
entry in ``study.config``; the runner and the procedures do not change.
"""

from collections.abc import Mapping
from typing import Any, Protocol

from sandbox_aero.experiments.procedure_execution import Observation, SampleInput
from sandbox_aero.study.conditions import Condition
from sandbox_aero.study.streams import SeedStreams


class ScenarioPort(Protocol):
    kind: str
    label: str
    response: str
    components: Mapping[str, int]

    def build_samples(
        self,
        *,
        condition: Condition | None,
        streams: SeedStreams,
        count: int,
        campaign_id: int,
        campaign_seed: int,
    ) -> tuple[SampleInput, ...]: ...

    def execute(self, sample: SampleInput) -> Observation: ...

    def reference_row(self, sample: SampleInput, observation: Observation) -> dict[str, Any]: ...

    def doe_columns(self, payload: Any) -> dict[str, float]:
        """Inputs of one sample under the alias names of the ASA simulation."""
        ...
