"""Sequential online campaign orchestration without scenario-specific knowledge."""

import logging
from dataclasses import dataclass
from typing import Literal

from sandbox_aero.experiments.procedure_execution import Observation, SampleSource, ScenarioExecutor
from sandbox_aero.stopping.procedures import AcquisitionRequest, Procedure, ProcedureOutcome

logger = logging.getLogger(__name__)
type CampaignStatus = Literal[
    "completed", "n_max_reached", "source_exhausted", "budget_insufficient", "failed"
]


@dataclass(frozen=True)
class CampaignConfig:
    campaign_id: int
    campaign_seed: int
    scenario_id: str
    procedure_id: str
    n_max: int

    def __post_init__(self) -> None:
        for name in ("campaign_id", "campaign_seed", "n_max"):
            value = getattr(self, name)
            minimum = 0 if name == "campaign_seed" else 1
            if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
                raise ValueError(f"{name} must be an integer >= {minimum}")
        for name in ("scenario_id", "procedure_id"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} must be a nonempty string")


@dataclass(frozen=True)
class AcquisitionEvent:
    request: AcquisitionRequest
    fulfilled: int


@dataclass(frozen=True)
class CampaignResult[T, D]:
    config: CampaignConfig
    observations: tuple[Observation[T, D], ...]
    events: tuple[AcquisitionEvent, ...]
    attempted: int
    failed_attempts: int
    status: CampaignStatus
    outcome: ProcedureOutcome | None
    error: str | None

    @property
    def cost(self) -> int:
        """Successfully executed and validated observations, not requested rows."""
        return len(self.observations)


def run_campaign[T, D](
    config: CampaignConfig,
    *,
    source: SampleSource[T],
    executor: ScenarioExecutor[T, D],
    procedure: Procedure,
) -> CampaignResult[T, D]:
    """Execute only authorized requests; retain partial evidence on operational failure.

    Sources and procedures must be fresh per run. No retries, concurrency or IO.
    A non-fitting indivisible request is refused before any scenario call.
    """
    if not isinstance(config, CampaignConfig):
        raise ValueError("config must be a CampaignConfig")
    state = _CampaignRun(config, source, executor, procedure)
    return state.run()


class _CampaignRun[T, D]:
    def __init__(
        self, config, source: SampleSource[T], executor: ScenarioExecutor[T, D], procedure
    ):
        self.config: CampaignConfig = config
        self.source = source
        self.executor = executor
        self.procedure: Procedure = procedure
        self.observations: list[Observation[T, D]] = []
        self.events: list[AcquisitionEvent] = []
        self.attempted = 0
        self.failed_attempts = 0
        self.last_id = 0
        self.outcome: ProcedureOutcome | None = None

    def run(self) -> CampaignResult[T, D]:
        try:
            action = self.procedure.start()
            self.outcome = self.procedure.snapshot()
            while True:
                if isinstance(action, ProcedureOutcome):
                    if action.sample_count != len(self.observations) or action.stop_reason is None:
                        raise ValueError(
                            "terminal outcome must match executed count and give a reason"
                        )
                    self.outcome = action
                    return self._result("completed")
                if not isinstance(action, AcquisitionRequest):
                    raise ValueError("procedure must return a request or outcome")
                remaining = self.config.n_max - len(self.observations)
                if remaining == 0:
                    return self._result("n_max_reached")
                available = self.source.remaining
                if isinstance(available, bool) or not isinstance(available, int) or available < 0:
                    raise ValueError("source.remaining must be a non-negative integer")
                count = min(action.count, remaining, available)
                if count < action.count and not action.allow_partial:
                    self.events.append(AcquisitionEvent(action, 0))
                    status = (
                        "budget_insufficient" if remaining < action.count else "source_exhausted"
                    )
                    return self._result(status)
                if count == 0:
                    self.events.append(AcquisitionEvent(action, 0))
                    return self._result("source_exhausted")
                batch = self._execute_request(action, count)
                action = self.procedure.receive(batch)
                self.outcome = self.procedure.snapshot()
        except Exception as error:
            logger.exception(
                "Campaign %s failed for %s", self.config.campaign_id, self.config.procedure_id
            )
            return self._result("failed", error=f"{type(error).__name__}: {error}")

    def _execute_request(
        self, request: AcquisitionRequest, count: int
    ) -> tuple[Observation[T, D], ...]:
        samples = self.source.take(count)
        if len(samples) != count:
            raise ValueError("source did not fulfill the requested input count")
        start = len(self.observations)
        try:
            for sample in samples:
                if (sample.campaign_id, sample.campaign_seed) != (
                    self.config.campaign_id,
                    self.config.campaign_seed,
                ) or sample.sample_id <= self.last_id:
                    raise ValueError(
                        "source inputs must match campaign and have ordered unique IDs"
                    )
                self.attempted += 1
                try:
                    observation = self.executor(sample)
                    if not isinstance(observation, Observation) or observation.sample != sample:
                        raise ValueError("executor must preserve the input identity and payload")
                except Exception:
                    self.failed_attempts += 1
                    raise
                self.observations.append(observation)
                self.last_id = sample.sample_id
        finally:
            self.events.append(AcquisitionEvent(request, len(self.observations) - start))
        return tuple(self.observations[start:])

    def _result(self, status: CampaignStatus, *, error: str | None = None) -> CampaignResult[T, D]:
        return CampaignResult(
            self.config,
            tuple(self.observations),
            tuple(self.events),
            self.attempted,
            self.failed_attempts,
            status,
            self.outcome,
            error,
        )
