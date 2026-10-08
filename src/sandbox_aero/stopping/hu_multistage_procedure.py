"""Hu (2021) corrected multistage normal-mean FWCI, equations (4)–(7).

Pilot and complete groups until the accelerated boundary, then one frozen
complement. Correction epsilon=(z²+5)/(2*rho); not a finite coverage guarantee.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from math import ceil, isfinite
from statistics import NormalDist, mean, variance

from sandbox_aero.experiments.procedure_execution import Observation
from sandbox_aero.stopping.procedures import AcquisitionRequest, ProcedureOutcome


@dataclass(frozen=True)
class HuMultistageConfig:
    pilot_size: int
    group_size: int
    rho: float
    absolute_half_width: float
    confidence_level: float = 0.95

    def __post_init__(self) -> None:
        for name in ("pilot_size", "group_size"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, int) or value < 1:
                raise ValueError(f"{name} must be a positive integer")
        if (self.pilot_size - 1) % self.group_size or self.pilot_size - 1 <= 2:
            raise ValueError("pilot_size must equal group_size*m0+1 with m0>2/group_size")
        for name in ("rho", "absolute_half_width", "confidence_level"):
            value = getattr(self, name)
            if (
                isinstance(value, bool)
                or not isinstance(value, int | float)
                or not isfinite(value)
                or value <= 0
            ):
                raise ValueError(f"{name} must be positive finite and numeric")
        if self.rho > 1 or self.confidence_level >= 1 or (1 + self.confidence_level) / 2 >= 1:
            raise ValueError(
                "rho must be <=1 and confidence_level must allow a finite normal quantile"
            )
        if not isfinite(self.epsilon):
            raise ValueError("rho produces a non-finite correction")
        try:
            weight = (self.critical_value / self.absolute_half_width) ** 2
        except OverflowError as error:
            raise ValueError("absolute_half_width produces overflowing weight") from error
        if not isfinite(weight) or weight <= 0:
            raise ValueError("absolute_half_width must allow finite positive weight")

    @property
    def critical_value(self) -> float:
        return NormalDist().inv_cdf((1 + self.confidence_level) / 2)

    @property
    def epsilon(self) -> float:
        return (self.critical_value**2 + 5) / (2 * self.rho)


class HuMultistageProcedure:
    """Independent corrected branch; cap external, native interval only at completion."""

    def __init__(self, config: HuMultistageConfig) -> None:
        if not isinstance(config, HuMultistageConfig):
            raise ValueError("config must be a HuMultistageConfig")
        self.config = config
        self._weight = (config.critical_value / config.absolute_half_width) ** 2
        self._phase = "new"
        self._expected = config.pilot_size
        self._responses: list[float] = []
        self._target: int | None = None
        self._campaign: tuple[int, int] | None = None
        self._last_id = 0
        self._outcome = ProcedureOutcome(
            0, None, None, "Hu corrected multistage normal-mean FWCI", None
        )

    @property
    def target_size(self) -> int | None:
        return self._target

    def start(self) -> AcquisitionRequest:
        if self._phase != "new":
            raise ValueError("procedure has already started")
        self._phase = "pilot"
        return AcquisitionRequest(self._expected, self._phase)

    def receive(self, observations: Sequence[Observation]) -> AcquisitionRequest | ProcedureOutcome:
        if self._phase in ("new", "terminal"):
            raise ValueError("procedure must be started and nonterminal")
        values = tuple(observations)
        if len(values) != self._expected:
            raise ValueError("observations must fulfill the complete request")
        campaign, last_id = self._validate_observations(values)
        responses = self._responses + [o.response for o in values]
        n = len(responses)
        target = self._target
        if self._phase != "complement":
            projected = self._weight * variance(responses)
            if n >= self.config.rho * projected:
                target = max(n, ceil(projected + self.config.epsilon))
        terminal = target == n
        estimate = mean(responses)
        d = self.config.absolute_half_width
        outcome = ProcedureOutcome(
            n,
            estimate,
            (estimate - d, estimate + d) if terminal else None,
            "sample mean; Hu corrected multistage normal-mean FWCI (4)-(7)",
            "multistage_completed" if terminal else None,
        )
        self._responses, self._campaign, self._last_id = responses, campaign, last_id
        self._target, self._outcome = target, outcome
        if terminal:
            self._phase = "terminal"
            return outcome
        if target is None:
            self._phase, self._expected = "group", self.config.group_size
        else:
            self._phase, self._expected = "complement", target - n
        return AcquisitionRequest(self._expected, self._phase)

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
