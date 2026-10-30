"""Local AsaPy-inspired mean and standard deviation stability procedure."""

from collections.abc import Sequence
from dataclasses import dataclass
from math import isfinite

from sandbox_aero.experiments.procedure_execution import Observation
from sandbox_aero.stopping.contracts import (
    DEFAULT_ASAPY_THRESHOLD,
    DEFAULT_CONFIDENCE_LEVEL,
    STOP_REASON_ASAPY_RELATIVE_CHANGE_REACHED,
)
from sandbox_aero.stopping.criteria import asapy_stability_is_reached
from sandbox_aero.stopping.procedures import AcquisitionRequest, ProcedureOutcome
from sandbox_aero.stopping.statistics import CheckpointEvidence, calculate_checkpoint_evidence


@dataclass(frozen=True)
class AsapyInspiredConfig:
    """Statistical eligibility and acquisition cadence; operational cap is external."""

    n_min: int
    batch_size: int
    asapy_threshold: float = DEFAULT_ASAPY_THRESHOLD
    confidence_level: float = DEFAULT_CONFIDENCE_LEVEL

    def __post_init__(self) -> None:
        _validate_positive_integer("n_min", self.n_min)
        _validate_positive_integer("batch_size", self.batch_size)
        for name in ("asapy_threshold", "confidence_level"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, int | float):
                raise ValueError(f"{name} must be numeric")
            if not isfinite(value) or value <= 0:
                raise ValueError(f"{name} must be positive and finite")
        if self.confidence_level >= 1:
            raise ValueError("confidence_level must be between 0 and 1")


class AsapyInspiredProcedure:
    """Local stability heuristic, requiring previous accumulated mean and deviation.

    The conventional t-interval is diagnostic only and never determines stopping.
    """

    def __init__(self, config: AsapyInspiredConfig) -> None:
        if not isinstance(config, AsapyInspiredConfig):
            raise ValueError("config must be a AsapyInspiredConfig")
        self.config = config
        self._responses: list[float] = []
        self._started = False
        self._terminal = False
        self._previous_mean: float | None = None
        self._previous_deviation: float | None = None
        self._campaign: tuple[int, int] | None = None
        self._last_sample_id = 0
        self._outcome = ProcedureOutcome(
            0, None, None, "mean/deviation stability; conventional t interval diagnostic", None
        )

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
        evidence = calculate_checkpoint_evidence(
            responses,
            confidence_level=self.config.confidence_level,
            previous_mean_estimate=self._previous_mean,
            previous_standard_deviation=self._previous_deviation,
        )
        self._terminal = self._is_stable(evidence)
        self._previous_mean = evidence.mean_estimate
        self._previous_deviation = evidence.standard_deviation
        self._responses = responses
        self._campaign, self._last_sample_id = campaign, last_id
        interval = None
        if evidence.ci_lower is not None and evidence.ci_upper is not None:
            interval = (evidence.ci_lower, evidence.ci_upper)
        self._outcome = ProcedureOutcome(
            sample_count=len(responses),
            estimate=evidence.mean_estimate,
            interval=interval,
            definition="mean/deviation stability; conventional t interval diagnostic",
            stop_reason=STOP_REASON_ASAPY_RELATIVE_CHANGE_REACHED if self._terminal else None,
        )
        return self._outcome if self._terminal else self._request()

    def snapshot(self) -> ProcedureOutcome:
        return self._outcome

    def _is_stable(self, evidence: CheckpointEvidence) -> bool:
        return asapy_stability_is_reached(
            evidence, n_min=self.config.n_min, threshold=self.config.asapy_threshold
        )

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
