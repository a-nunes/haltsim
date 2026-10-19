"""Mukhopadhyay–Wang (2020) P#₁,k: mean within-group variance (3.1), rule (3.13).

The all-position quadratic contrasts simplify exactly to unbiased group variance.
No random permutation is needed; group membership must remain fixed. Normal iid
is required for the source guarantees, not established by this implementation.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from math import isfinite
from statistics import NormalDist, mean, variance

from sandbox_aero.experiments.procedure_execution import Observation
from sandbox_aero.stopping.procedures import AcquisitionRequest, ProcedureOutcome


@dataclass(frozen=True)
class GroupedVarianceConfig:
    pilot_groups: int
    group_size: int
    absolute_half_width: float
    confidence_level: float = 0.95

    def __post_init__(self) -> None:
        for name in ("pilot_groups", "group_size"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, int) or value < 2:
                raise ValueError(f"{name} must be an integer >=2")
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
        try:
            weight = (
                NormalDist().inv_cdf((1 + self.confidence_level) / 2) / self.absolute_half_width
            ) ** 2
        except OverflowError as error:
            raise ValueError("absolute_half_width produces overflowing weight") from error
        if not isfinite(weight) or weight <= 0:
            raise ValueError("absolute_half_width must allow finite positive weight")


class GroupedVarianceProcedure:
    """Local group state; no common sample variance, cap or IO inside procedure."""

    def __init__(self, config: GroupedVarianceConfig) -> None:
        if not isinstance(config, GroupedVarianceConfig):
            raise ValueError("config must be a GroupedVarianceConfig")
        self.config = config
        self._weight = (
            NormalDist().inv_cdf((1 + config.confidence_level) / 2) / config.absolute_half_width
        ) ** 2
        self._started = False
        self._responses: list[float] = []
        self._group_variances: list[float] = []
        self._campaign: tuple[int, int] | None = None
        self._last_id = 0
        self._outcome = ProcedureOutcome(
            0, None, None, "P#1,k normal-mean grouped-variance FWCI", None
        )

    @property
    def group_count(self) -> int:
        return len(self._group_variances)

    @property
    def scale_estimate(self) -> float | None:
        if not self._group_variances:
            return None
        return mean(self._group_variances)

    def start(self) -> AcquisitionRequest:
        if self._started:
            raise ValueError("procedure has already started")
        self._started = True
        return AcquisitionRequest(self.config.pilot_groups * self.config.group_size, "pilot_groups")

    def receive(self, observations: Sequence[Observation]) -> AcquisitionRequest | ProcedureOutcome:
        if not self._started or self._outcome.stop_reason is not None:
            raise ValueError("procedure must be started and nonterminal")
        values = tuple(observations)
        k = self.config.group_size
        expected = k if self._responses else self.config.pilot_groups * k
        if len(values) != expected:
            raise ValueError("observations must fulfill complete groups")
        campaign, last_id = self._validate_observations(values)
        added = [o.response for o in values]
        group_variances = [variance(added[i : i + k]) for i in range(0, len(added), k)]
        variances = self._group_variances + group_variances
        scale = mean(variances)
        terminal = len(variances) >= self._weight * scale / k
        responses = self._responses + added
        estimate = mean(responses)
        d = self.config.absolute_half_width
        outcome = ProcedureOutcome(
            len(responses),
            estimate,
            (estimate - d, estimate + d) if terminal else None,
            f"sample mean; P#1,k grouped-variance FWCI (3.1),(3.13); groups={len(variances)}",
            "grouped_variance_completed" if terminal else None,
        )
        self._responses, self._group_variances = responses, variances
        self._campaign, self._last_id, self._outcome = campaign, last_id, outcome
        return outcome if terminal else AcquisitionRequest(k, "group")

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
