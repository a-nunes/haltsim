"""Steland–Chang (2021), univariate two-stage FWCI, equations (2.4)–(2.5).

Three independent preliminary observations estimate scale, then two principal
stages. Uses unbiased variance as in section 5.1 simulations. Preliminary data
count toward cost, but not the principal estimate. No cap or IO inside method.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from math import floor, isfinite, sqrt
from statistics import NormalDist, mean, variance

from sandbox_aero.experiments.procedure_execution import Observation
from sandbox_aero.stopping.procedures import AcquisitionRequest, ProcedureOutcome


@dataclass(frozen=True)
class StelandChangConfig:
    minimum_initial_size: int
    absolute_half_width: float
    confidence_level: float = 0.95

    def __post_init__(self) -> None:
        if (
            isinstance(self.minimum_initial_size, bool)
            or not isinstance(self.minimum_initial_size, int)
            or self.minimum_initial_size < 2
        ):
            raise ValueError("minimum_initial_size must be an integer >= 2")
        for name in ("absolute_half_width", "confidence_level"):
            value = getattr(self, name)
            if (
                isinstance(value, bool)
                or not isinstance(value, int | float)
                or not isfinite(value)
                or value <= 0
            ):
                raise ValueError(f"{name} must be positive finite and numeric")
        if self.confidence_level >= 1 or (1 + self.confidence_level) / 2 >= 1:
            raise ValueError("confidence_level must allow a finite normal quantile")
        ratio = NormalDist().inv_cdf((1 + self.confidence_level) / 2) / self.absolute_half_width
        if not isfinite(ratio) or ratio <= 0:
            raise ValueError("absolute_half_width must allow a finite positive scale")


class StelandChangProcedure:
    def __init__(self, config: StelandChangConfig) -> None:
        if not isinstance(config, StelandChangConfig):
            raise ValueError("config must be a StelandChangConfig")
        self.config = config
        self._ratio = (
            NormalDist().inv_cdf((1 + config.confidence_level) / 2) / config.absolute_half_width
        )
        self._phase = "new"
        self._expected = 3
        self._initial_size: int | None = None
        self._target_size: int | None = None
        self._principal: list[float] = []
        self._campaign: tuple[int, int] | None = None
        self._last_id = 0
        self._cost = 0
        self._outcome = ProcedureOutcome(0, None, None, "Steland-Chang; no principal data", None)

    @property
    def initial_size(self) -> int | None:
        return self._initial_size

    @property
    def target_size(self) -> int | None:
        return self._target_size

    def start(self) -> AcquisitionRequest:
        if self._phase != "new":
            raise ValueError("procedure has already started")
        self._phase = "preliminary"
        return AcquisitionRequest(3, self._phase)

    def receive(self, observations: Sequence[Observation]) -> AcquisitionRequest | ProcedureOutcome:
        if self._phase in ("new", "terminal"):
            raise ValueError("procedure must be started and nonterminal")
        values = tuple(observations)
        if len(values) != self._expected:
            raise ValueError("observations must fulfill the complete stage")
        campaign, last_id = self._validate_observations(values)
        responses = [o.response for o in values]
        if self._phase == "preliminary":
            size = max(
                self.config.minimum_initial_size, floor(self._ratio * sqrt(variance(responses))) + 1
            )
            self._initial_size = size
            self._phase, self._expected = "initial", size
            action = AcquisitionRequest(size, self._phase)
        else:
            principal = self._principal + responses
            if self._phase == "initial":
                target = max(
                    len(principal), floor(variance(principal) * self._ratio * self._ratio) + 1
                )
                self._target_size = target
            else:
                target = self._target_size
            terminal = len(principal) == target
            estimate = mean(principal)
            d = self.config.absolute_half_width
            outcome = ProcedureOutcome(
                self._cost + len(values),
                estimate,
                (estimate - d, estimate + d) if terminal else None,
                f"principal sample mean (n={len(principal)}); 3 preliminary observations excluded; "
                "Steland-Chang fixed absolute width interval (2.4)-(2.5)",
                "two_stage_completed" if terminal else None,
            )
            self._principal = principal
            self._outcome = outcome
            if terminal:
                self._phase = "terminal"
                action = outcome
            else:
                self._phase, self._expected = "complement", target - len(principal)
                action = AcquisitionRequest(self._expected, self._phase)
        self._campaign, self._last_id = campaign, last_id
        self._cost += len(values)
        if self._phase == "initial":
            self._outcome = ProcedureOutcome(
                self._cost, None, None, "3 preliminary observations; no principal estimate", None
            )
        return action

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
