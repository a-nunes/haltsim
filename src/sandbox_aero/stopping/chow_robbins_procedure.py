"""Chow–Robbins mean FWCI, as described by Mukhopadhyay–Zhang (2020), (3.3).

Pilot then unit acquisition; normal critical value, sample variance plus 1/n.
The native terminal interval is mean ± absolute_half_width, not a Student t CI.
No finite-sample coverage guarantee or operational cap is imposed here.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from math import isfinite
from statistics import NormalDist, mean, variance

from sandbox_aero.experiments.procedure_execution import Observation
from sandbox_aero.stopping.procedures import AcquisitionRequest, ProcedureOutcome

DEFINITION = "sample mean; Chow-Robbins fixed absolute width interval (3.1)-(3.3)"


@dataclass(frozen=True)
class ChowRobbinsConfig:
    pilot_size: int
    absolute_half_width: float
    confidence_level: float = 0.95

    def __post_init__(self) -> None:
        if (
            isinstance(self.pilot_size, bool)
            or not isinstance(self.pilot_size, int)
            or self.pilot_size < 2
        ):
            raise ValueError("pilot_size must be an integer >= 2")
        for name in ("absolute_half_width", "confidence_level"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, int | float) or not isfinite(value):
                raise ValueError(f"{name} must be finite and numeric")
            if value <= 0:
                raise ValueError(f"{name} must be positive")
        if self.confidence_level >= 1:
            raise ValueError("confidence_level must be between 0 and 1")
        probability = (1 + self.confidence_level) / 2
        if probability >= 1:
            raise ValueError("confidence_level is too close to 1 for the normal quantile")
        try:
            boundary_weight = (NormalDist().inv_cdf(probability) / self.absolute_half_width) ** 2
        except OverflowError as error:
            raise ValueError(
                "absolute_half_width produces an overflowing boundary weight"
            ) from error
        if not isfinite(boundary_weight) or boundary_weight <= 0:
            raise ValueError(
                "absolute_half_width cannot represent a finite positive boundary weight"
            )


class ChowRobbinsProcedure:
    """Independent scalar procedure; retain mean but no native interval until terminal."""

    def __init__(self, config: ChowRobbinsConfig) -> None:
        if not isinstance(config, ChowRobbinsConfig):
            raise ValueError("config must be a ChowRobbinsConfig")
        self.config = config
        self._weight = (
            NormalDist().inv_cdf((1 + config.confidence_level) / 2) / config.absolute_half_width
        ) ** 2
        self._responses: list[float] = []
        self._started = False
        self._campaign: tuple[int, int] | None = None
        self._last_id = 0
        self._outcome = ProcedureOutcome(0, None, None, DEFINITION, None)

    def start(self) -> AcquisitionRequest:
        if self._started:
            raise ValueError("procedure has already started")
        self._started = True
        return AcquisitionRequest(self.config.pilot_size, "pilot")

    def receive(self, observations: Sequence[Observation]) -> AcquisitionRequest | ProcedureOutcome:
        if not self._started or self._outcome.stop_reason is not None:
            raise ValueError("procedure must be started and nonterminal")
        values = tuple(observations)
        expected = 1 if self._responses else self.config.pilot_size
        if len(values) != expected:
            raise ValueError("observations must fulfill the complete acquisition request")
        campaign, last_id = self._validate_observations(values)
        responses = self._responses + [o.response for o in values]
        n = len(responses)
        estimate = mean(responses)
        sample_variance = variance(responses)
        terminal = n >= self._weight * (sample_variance + 1 / n)
        interval = None
        if terminal:
            d = self.config.absolute_half_width
            interval = (estimate - d, estimate + d)
        outcome = ProcedureOutcome(
            n,
            estimate,
            interval,
            DEFINITION,
            "absolute_width_reached" if terminal else None,
        )
        self._responses = responses
        self._campaign, self._last_id = campaign, last_id
        self._outcome = outcome
        return outcome if terminal else AcquisitionRequest(1, "sequential")

    def snapshot(self) -> ProcedureOutcome:
        return self._outcome

    def _validate_observations(
        self, values: tuple[Observation, ...]
    ) -> tuple[tuple[int, int], int]:
        campaign = self._campaign
        last_id = self._last_id
        for observation in values:
            if not isinstance(observation, Observation):
                raise ValueError("observations must contain Observation values")
            if isinstance(observation.response, bool) or not isfinite(observation.response):
                raise ValueError("responses must be finite numeric values")
            sample = observation.sample
            identity = (sample.campaign_id, sample.campaign_seed)
            if campaign is None:
                campaign = identity
            if identity != campaign or sample.sample_id <= last_id:
                raise ValueError("observations must be ordered unique inputs from one campaign")
            last_id = sample.sample_id
        assert campaign is not None
        return campaign, last_id
