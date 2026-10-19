"""Dong–Glynn (2019) relative STSb, section 2.2, calibrated m=10/95%.

Discrete equal-batch checkpoints are a documented specialization. Calibration
is numerical and limiting positivity is conjectured; no finite coverage claim.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from math import floor, isfinite, sqrt
from statistics import mean

from sandbox_aero.experiments.procedure_execution import Observation
from sandbox_aero.stopping.procedures import AcquisitionRequest, ProcedureOutcome

STS_BATCH_COUNT = 10
STS_CRITICAL_VALUE = 3.45
STS_CONFIDENCE_LEVEL = 0.95


@dataclass(frozen=True)
class STSRelativeConfig:
    relative_epsilon: float
    beta: float
    batch_count: int = STS_BATCH_COUNT
    confidence_level: float = STS_CONFIDENCE_LEVEL
    critical_value: float = STS_CRITICAL_VALUE

    def __post_init__(self) -> None:
        if (
            isinstance(self.batch_count, bool)
            or not isinstance(self.batch_count, int)
            or self.batch_count != 10
        ):
            raise ValueError("this calibration requires batch_count=10")
        if self.confidence_level != 0.95 or self.critical_value != 3.45:
            raise ValueError(
                "this calibration requires confidence_level=0.95 and critical_value=3.45"
            )
        for name in ("relative_epsilon", "beta"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, int | float) or not isfinite(value):
                raise ValueError(f"{name} must be finite numeric")
        if not 0 < self.relative_epsilon < 1:
            raise ValueError("relative_epsilon must be between 0 and 1")
        if not 0.5 < self.beta < 1:
            raise ValueError("beta must be between 0.5 and 1; beta<gamma is a scenario assumption")
        try:
            threshold = self.relative_epsilon ** (-1 / self.beta)
        except OverflowError as error:
            raise ValueError("epsilon produces overflowing initial threshold") from error
        if not isfinite(threshold):
            raise ValueError("epsilon must allow finite initial threshold")

    @property
    def first_checkpoint(self) -> int:
        threshold = self.relative_epsilon ** (-1 / self.beta)
        return max(self.batch_count, (floor(threshold / self.batch_count) + 1) * self.batch_count)


class STSRelativeProcedure:
    """Local prefix with fixed internal batch count; no consistent variance required."""

    def __init__(self, config: STSRelativeConfig) -> None:
        if not isinstance(config, STSRelativeConfig):
            raise ValueError("config must be an STSRelativeConfig")
        self.config = config
        self._started = False
        self._responses: list[float] = []
        self._campaign: tuple[int, int] | None = None
        self._last_id = 0
        self._scale: float | None = None
        self._outcome = ProcedureOutcome(
            0, None, None, "relative STSb calibrated m10/95%; no data", None
        )

    @property
    def scale_estimate(self) -> float | None:
        return self._scale

    def start(self) -> AcquisitionRequest:
        if self._started:
            raise ValueError("procedure has already started")
        self._started = True
        return AcquisitionRequest(self.config.first_checkpoint, "initial_sts")

    def receive(self, observations: Sequence[Observation]) -> AcquisitionRequest | ProcedureOutcome:
        if not self._started or self._outcome.stop_reason is not None:
            raise ValueError("procedure must be started and nonterminal")
        values = tuple(observations)
        expected = self.config.batch_count if self._responses else self.config.first_checkpoint
        if len(values) != expected:
            raise ValueError("observations must fulfill complete STS checkpoint")
        campaign, last_id = self._validate_observations(values)
        responses = self._responses + [o.response for o in values]
        n = len(responses)
        m = self.config.batch_count
        length = n // m
        estimate = mean(responses)
        batches = [mean(responses[i * length : (i + 1) * length]) for i in range(m)]
        scale = sqrt(sum((value - estimate) ** 2 for value in batches) / (m * (m - 1)))
        positive = estimate > 0
        terminal = (
            positive
            and self.config.critical_value * scale < self.config.relative_epsilon * abs(estimate)
        )
        epsilon = self.config.relative_epsilon
        outcome = ProcedureOutcome(
            n,
            estimate,
            (estimate * (1 - epsilon), estimate * (1 + epsilon)) if terminal else None,
            "Dong-Glynn relative STSb; equal-prefix batches; "
            + ("positive_mean" if positive else "nonpositive_mean: outside implemented domain"),
            "sts_relative_reached" if terminal else None,
        )
        self._responses, self._campaign, self._last_id = responses, campaign, last_id
        self._scale, self._outcome = scale, outcome
        return outcome if terminal else AcquisitionRequest(m, "sts_checkpoint")

    def snapshot(self) -> ProcedureOutcome:
        return self._outcome

    def _validate_observations(
        self, values: tuple[Observation, ...]
    ) -> tuple[tuple[int, int], int]:
        campaign, last_id = self._campaign, self._last_id
        for observation in values:
            if (
                not isinstance(observation, Observation)
                or isinstance(observation.response, bool)
                or not isfinite(observation.response)
            ):
                raise ValueError("finite numeric Observation values required")
            identity = (observation.sample.campaign_id, observation.sample.campaign_seed)
            if campaign is None:
                campaign = identity
            if identity != campaign or observation.sample.sample_id <= last_id:
                raise ValueError("ordered unique observations from one campaign required")
            last_id = observation.sample.sample_id
        assert campaign is not None
        return campaign, last_id
