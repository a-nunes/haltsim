"""Ordered in-memory cursors and the saved flight campaign plan adapter."""

from collections.abc import Iterable
from pathlib import Path

from sandbox_aero.experiments.procedure_execution import SampleInput
from sandbox_aero.sampling.campaign_plans import load_campaign_plan
from sandbox_aero.scenarios.route_execution import RoutePayload
from sandbox_aero.scenarios.route_scenario import DEFAULT_ROUTE_DISTANCE_NM


class CampaignSource[T]:
    """Own an immutable input sequence and an independent, non-resetting cursor."""

    def __init__(self, samples: Iterable[SampleInput[T]]) -> None:
        self._samples = tuple(samples)
        self._cursor = 0
        if not all(isinstance(sample, SampleInput) for sample in self._samples):
            raise ValueError("samples must contain SampleInput values")
        if self._samples:
            campaign = self._samples[0]
            if any(
                (sample.campaign_id, sample.campaign_seed)
                != (campaign.campaign_id, campaign.campaign_seed)
                for sample in self._samples
            ):
                raise ValueError("source must contain a single campaign")
            ids = [sample.sample_id for sample in self._samples]
            if ids != sorted(set(ids)):
                raise ValueError("sample IDs must be unique and increasing")

    @property
    def remaining(self) -> int:
        """Inputs still available without executing the scenario."""
        return len(self._samples) - self._cursor

    def take(self, count: int) -> tuple[SampleInput[T], ...]:
        """Consume a complete request; invalid/oversized requests leave cursor intact."""
        if isinstance(count, bool) or not isinstance(count, int) or count <= 0:
            raise ValueError("count must be a positive integer")
        if count > self.remaining:
            raise ValueError("not enough inputs remaining for the complete request")
        end = self._cursor + count
        samples = self._samples[self._cursor : end]
        self._cursor = end
        return samples


def load_route_campaign_source(
    path: Path, *, route_distance_nm: float = DEFAULT_ROUTE_DISTANCE_NM
) -> CampaignSource[RoutePayload]:
    """Load the flight campaign plan CSV once, without generating or simulating inputs."""
    plan = load_campaign_plan(path)
    return CampaignSource(
        SampleInput(
            campaign_id=int(row.campaign_id),
            campaign_seed=int(row.campaign_seed),
            sample_id=int(row.sample_id),
            seed=int(row.seed),
            payload=RoutePayload(
                altitude_ft=float(row.altitude_ft),
                speed_kt=float(row.speed_kt),
                route_distance_nm=route_distance_nm,
            ),
        )
        for row in plan.itertuples(index=False)
    )
