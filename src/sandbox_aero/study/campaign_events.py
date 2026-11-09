"""Per-campaign events of the adequacy requirements and the diagnostics (v1.0 §7.3, U10)."""

from dataclasses import dataclass
from math import isfinite

COMPLETED_STATUS = "completed"
# Valid outcomes that enter the rates (U17); other statuses are T investigations.
STATISTICAL_STATUSES = frozenset({"completed", "n_max_reached", "budget_insufficient"})


@dataclass(frozen=True)
class MethodRecord:
    """Native terminal output of one method in one campaign; absent stays None."""

    campaign_id: int
    method: str
    status: str
    cost: int
    estimate: float | None
    interval: tuple[float, float] | None
    stop_reason: str | None


@dataclass(frozen=True)
class EventRule:
    """Reference ``r`` and requested relative precision ``epsilon``; ``d = epsilon * r``."""

    reference: float
    relative_precision: float

    def __post_init__(self) -> None:
        if not isfinite(self.reference) or self.reference <= 0:
            raise ValueError("reference must be finite and positive")
        if not isfinite(self.relative_precision) or not 0 < self.relative_precision < 1:
            raise ValueError("relative_precision must be between 0 and 1")

    @property
    def half_width_target(self) -> float:
        return self.relative_precision * self.reference

    @property
    def declared_uncertainty_bound(self) -> float:
        """S2 bound on the declared half-width: ``h <= d(1+epsilon)``."""
        return self.half_width_target * (1 + self.relative_precision)


@dataclass(frozen=True)
class CampaignEvents:
    completed: bool
    declared_uncertainty: bool
    accurate: bool
    interval_available: bool
    contains_reference: bool | None


def score_campaign(record: MethodRecord, rule: EventRule) -> CampaignEvents:
    """S1 native completion; S2 ``h <= d(1+epsilon)``; accuracy ``|x - r| <= d``.

    A missing interval or estimate makes its event false (absence, never zero).
    Containment is conditional: None when no interval exists.
    """
    r, d, bound = rule.reference, rule.half_width_target, rule.declared_uncertainty_bound
    interval = record.interval
    half_width = None if interval is None else (interval[1] - interval[0]) / 2
    return CampaignEvents(
        completed=record.status == COMPLETED_STATUS,
        declared_uncertainty=half_width is not None and half_width <= bound,
        accurate=record.estimate is not None and abs(record.estimate - r) <= d,
        interval_available=interval is not None,
        contains_reference=None if interval is None else interval[0] <= r <= interval[1],
    )
