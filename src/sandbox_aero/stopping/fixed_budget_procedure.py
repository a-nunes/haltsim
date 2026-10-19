"""Independent fixed-budget comparator, without an imposed confidence interval."""

from collections.abc import Sequence
from dataclasses import dataclass
from statistics import mean

from sandbox_aero.experiments.procedure_execution import Observation
from sandbox_aero.stopping.contracts import STOP_REASON_FIXED_BUDGET_CONSUMED
from sandbox_aero.stopping.procedures import AcquisitionRequest, ProcedureOutcome


@dataclass(frozen=True)
class FixedBudgetConfig:
    sample_count: int

    def __post_init__(self) -> None:
        if (
            isinstance(self.sample_count, bool)
            or not isinstance(self.sample_count, int)
            or self.sample_count <= 0
        ):
            raise ValueError("sample_count must be a positive integer")


class FixedBudgetProcedure:
    def __init__(self, config: FixedBudgetConfig) -> None:
        self.config = config
        self._started = False
        self._outcome = ProcedureOutcome(0, None, None, "sample mean; no native interval", None)

    def start(self) -> AcquisitionRequest:
        if self._started:
            raise ValueError("procedure has already started")
        self._started = True
        return AcquisitionRequest(self.config.sample_count, "fixed_budget")

    def receive(self, observations: Sequence[Observation]) -> ProcedureOutcome:
        if not self._started or self._outcome.stop_reason is not None:
            raise ValueError("procedure must be started and nonterminal")
        if len(observations) != self.config.sample_count:
            raise ValueError("complete fixed budget required")
        identities = [(o.sample.campaign_id, o.sample.campaign_seed) for o in observations]
        ids = [o.sample.sample_id for o in observations]
        if len(set(identities)) != 1 or ids != sorted(set(ids)):
            raise ValueError("ordered unique observations from one campaign required")
        self._outcome = ProcedureOutcome(
            len(observations),
            mean(o.response for o in observations),
            None,
            "sample mean; no native interval",
            STOP_REASON_FIXED_BUDGET_CONSUMED,
        )
        return self._outcome

    def snapshot(self) -> ProcedureOutcome:
        return self._outcome
