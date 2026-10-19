"""Replay adapters: one simulated trajectory served to each procedure (v0.3, §4.4)."""

from sandbox_aero.experiments.procedure_execution import (
    Observation,
    SampleInput,
    SampleSource,
    ScenarioExecutor,
)
from sandbox_aero.sampling.campaign_source import CampaignSource


class RecordedTrajectory[T, D]:
    """Observations executed once; each run gets a fresh cursor and recorded responses."""

    def __init__(self, observations: tuple[Observation[T, D], ...]) -> None:
        self.observations = tuple(observations)
        self._by_id = {o.sample.sample_id: o for o in self.observations}
        if len(self._by_id) != len(self.observations):
            raise ValueError("recorded sample IDs must be unique")

    def source(self) -> CampaignSource[T]:
        """Fresh, independent cursor over the recorded inputs."""
        return CampaignSource(o.sample for o in self.observations)

    def execute(self, sample: SampleInput[T]) -> Observation[T, D]:
        """Return the recorded observation; never run the scenario again."""
        observation = self._by_id.get(sample.sample_id)
        if observation is None or observation.sample != sample:
            raise ValueError("sample is not part of the recorded trajectory")
        return observation


def record_trajectory[T, D](
    source: SampleSource[T], executor: ScenarioExecutor[T, D], *, n_max: int
) -> RecordedTrajectory[T, D]:
    """Execute up to ``n_max`` inputs once, in source order."""
    if isinstance(n_max, bool) or not isinstance(n_max, int) or n_max <= 0:
        raise ValueError("n_max must be a positive integer")
    samples = source.take(min(n_max, source.remaining))
    return RecordedTrajectory(tuple(executor(sample) for sample in samples))
