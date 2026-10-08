"""Flegal–Gong T2 relative magnitude rule, specialized to an iid scalar mean.

Explicit eligibility minimum; full width plus 1/n safeguard. No MCMC variance
estimation, cap or guaranteed finite-sample sequential coverage.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from math import isfinite, sqrt
from statistics import NormalDist, mean, stdev

from sandbox_aero.experiments.procedure_execution import Observation
from sandbox_aero.stopping.procedures import AcquisitionRequest, ProcedureOutcome


@dataclass(frozen=True)
class RelativeMagnitudeConfig:
    """Statistical eligibility and acquisition cadence; operational cap is external."""

    n_min: int
    batch_size: int
    relative_width: float = 0.04
    confidence_level: float = 0.95

    def __post_init__(self) -> None:
        _validate_positive_integer("n_min", self.n_min)
        if self.n_min < 2:
            raise ValueError("n_min must be >=2 for sample variance")
        _validate_positive_integer("batch_size", self.batch_size)
        for name in ("relative_width", "confidence_level"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, int | float):
                raise ValueError(f"{name} must be numeric")
            if not isfinite(value) or value <= 0:
                raise ValueError(f"{name} must be positive and finite")
        if self.confidence_level >= 1 or (1 + self.confidence_level) / 2 >= 1:
            raise ValueError("confidence_level must be between 0 and 1")


class RelativeMagnitudeProcedure:
    """Independent iid procedure; normal observed interval excludes the safeguard."""

    def __init__(self, config: RelativeMagnitudeConfig) -> None:
        if not isinstance(config, RelativeMagnitudeConfig):
            raise ValueError("config must be a RelativeMagnitudeConfig")
        self.config = config
        self._responses: list[float] = []
        self._started = False
        self._terminal = False
        self._campaign: tuple[int, int] | None = None
        self._last_sample_id = 0
        self._outcome = ProcedureOutcome(0, None, None, "iid sample mean; normal interval", None)

    def start(self) -> AcquisitionRequest:
        if self._started:
            raise ValueError("procedure has already started")
        self._started = True
        return self._request()

    def receive(self, observations: Sequence[Observation]) -> AcquisitionRequest | ProcedureOutcome:
        if not self._started or self._terminal:
            raise ValueError("procedure must be started and nonterminal")
        values = tuple(observations)
        if len(values) != self.config.batch_size:
            raise ValueError("observations must fulfill the complete acquisition request")
        campaign, last_id = self._validate_observations(values)
        responses = self._responses + [observation.response for observation in values]
        n = len(responses)
        estimate = mean(responses)
        half_width = None
        if n >= 2:
            half_width = (
                NormalDist().inv_cdf((1 + self.config.confidence_level) / 2)
                * stdev(responses)
                / sqrt(n)
            )
        self._terminal = (
            n >= self.config.n_min
            and half_width is not None
            and 2 * half_width + 1 / n <= self.config.relative_width * abs(estimate)
        )
        outcome = ProcedureOutcome(
            sample_count=n,
            estimate=estimate,
            interval=(estimate - half_width, estimate + half_width)
            if half_width is not None
            else None,
            definition=(
                "iid sample mean; normal interval; Flegal-Gong T2 magnitude rule with 1/n safeguard"
            ),
            stop_reason="relative_magnitude_reached" if self._terminal else None,
        )
        self._responses = responses
        self._campaign, self._last_sample_id = campaign, last_id
        self._outcome = outcome
        return self._outcome if self._terminal else self._request()

    def snapshot(self) -> ProcedureOutcome:
        return self._outcome

    def _request(self) -> AcquisitionRequest:
        phase = "eligibility" if len(self._responses) < self.config.n_min else "precision"
        return AcquisitionRequest(self.config.batch_size, phase)

    def _validate_observations(
        self, values: tuple[Observation, ...]
    ) -> tuple[tuple[int, int], int]:
        campaign = self._campaign
        last_id = self._last_sample_id
        for observation in values:
            if not isinstance(observation, Observation):
                raise ValueError("observations must contain Observation values")
            sample = observation.sample
            identity = (sample.campaign_id, sample.campaign_seed)
            if campaign is None:
                campaign = identity
            if identity != campaign or sample.sample_id <= last_id:
                raise ValueError("observations must be ordered unique inputs from one campaign")
            last_id = sample.sample_id
        assert campaign is not None
        return campaign, last_id


def _validate_positive_integer(name: str, value: int) -> None:
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ValueError(f"{name} must be a positive integer")
