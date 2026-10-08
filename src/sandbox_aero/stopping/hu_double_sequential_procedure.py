"""Hu (2022), normal-mean double-sequential FWCI, equations (3.3)–(3.4).

Complete groups until the accelerated boundary, then permanent unit acquisition.
No epsilon, regularizer or frozen horizon. Coverage results require normal iid
and asymptotic pilot conditions; this implementation does not establish them.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from math import isfinite
from statistics import NormalDist, mean, variance

from sandbox_aero.experiments.procedure_execution import Observation
from sandbox_aero.stopping.procedures import AcquisitionRequest, ProcedureOutcome


@dataclass(frozen=True)
class HuDoubleSequentialConfig:
    pilot_size: int
    group_size: int
    rho: float
    absolute_half_width: float
    confidence_level: float = 0.95

    def __post_init__(self) -> None:
        for name in ("pilot_size", "group_size"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, int) or value < 2:
                raise ValueError(f"{name} must be an integer >=2")
        if (self.pilot_size - 1) % self.group_size or self.pilot_size - 1 <= 2:
            raise ValueError("pilot_size must equal group_size*m1+1 with m1>2/group_size")
        for name in ("rho", "absolute_half_width", "confidence_level"):
            value = getattr(self, name)
            if (
                isinstance(value, bool)
                or not isinstance(value, int | float)
                or not isfinite(value)
                or value <= 0
            ):
                raise ValueError(f"{name} must be positive finite and numeric")
        if self.rho >= 1 or self.confidence_level >= 1 or (1 + self.confidence_level) / 2 >= 1:
            raise ValueError(
                "rho must be <1 and confidence_level must allow finite normal quantile"
            )
        try:
            weight = (
                NormalDist().inv_cdf((1 + self.confidence_level) / 2) / self.absolute_half_width
            ) ** 2
        except OverflowError as error:
            raise ValueError("absolute_half_width produces overflowing weight") from error
        if not isfinite(weight) or weight <= 0:
            raise ValueError("absolute_half_width must allow finite positive weight")


class HuDoubleSequentialProcedure:
    def __init__(self, config: HuDoubleSequentialConfig) -> None:
        if not isinstance(config, HuDoubleSequentialConfig):
            raise ValueError("config must be a HuDoubleSequentialConfig")
        self.config = config
        self._weight = (
            NormalDist().inv_cdf((1 + config.confidence_level) / 2) / config.absolute_half_width
        ) ** 2
        self._phase = "new"
        self._expected = config.pilot_size
        self._responses: list[float] = []
        self._campaign: tuple[int, int] | None = None
        self._last_id = 0
        self._outcome = ProcedureOutcome(
            0, None, None, "Hu double-sequential normal-mean FWCI", None
        )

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
        projected = self._weight * variance(responses)
        unit_phase = self._phase == "unit" or n >= self.config.rho * projected
        terminal = unit_phase and n >= projected
        estimate = mean(responses)
        d = self.config.absolute_half_width
        outcome = ProcedureOutcome(
            n,
            estimate,
            (estimate - d, estimate + d) if terminal else None,
            "sample mean; Hu double-sequential FWCI (3.3)-(3.4)",
            "double_sequential_completed" if terminal else None,
        )
        self._responses, self._campaign, self._last_id = responses, campaign, last_id
        self._outcome = outcome
        if terminal:
            self._phase = "terminal"
            return outcome
        self._phase = "unit" if unit_phase else "group"
        self._expected = 1 if unit_phase else self.config.group_size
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
