"""Technical extension demo: two-stage acquisition and a composed scalar scenario."""

from sandbox_aero.experiments.campaign_runner import CampaignConfig, run_campaign
from sandbox_aero.experiments.procedure_comparison import (
    ProcedureSpec,
    compare_procedures,
    summarize_procedure_comparison,
)
from sandbox_aero.experiments.procedure_execution import Observation, SampleInput
from sandbox_aero.sampling.campaign_source import CampaignSource
from sandbox_aero.stopping.fixed_budget_procedure import FixedBudgetConfig, FixedBudgetProcedure
from sandbox_aero.stopping.procedures import AcquisitionRequest, ProcedureOutcome


class TwoStageControl:
    """Deterministic structural control, not a scientific stopping method."""

    def __init__(self):
        self.received = 0

    def start(self):
        return AcquisitionRequest(10, "initial")

    def receive(self, observations):
        expected = 10 if self.received == 0 else 7
        if len(observations) != expected:
            raise ValueError("complete stage required")
        self.received += len(observations)
        if self.received == 10:
            return AcquisitionRequest(7, "complement")
        return ProcedureOutcome(self.received, None, None, "structural control", "done")

    def snapshot(self):
        return ProcedureOutcome(self.received, None, None, "structural control", None)


def execute_control(sample):
    amplitude, gain = sample.payload
    return Observation(sample, amplitude * gain, {"amplitude": amplitude})


def main():
    samples = tuple(SampleInput(1, 2026, i, i, (2.0, 3.0)) for i in range(1, 21))
    results = compare_procedures(
        CampaignConfig(1, 2026, "scalar-control", "comparison", 20),
        source_factory=lambda: CampaignSource(samples),
        executor=execute_control,
        procedures=(
            ProcedureSpec("two-stage", TwoStageControl),
            ProcedureSpec("fixed", lambda: FixedBudgetProcedure(FixedBudgetConfig(20))),
        ),
    )
    assert [r.cost for r in results] == [17, 20]
    assert [e.fulfilled for e in results[0].events] == [10, 7]
    truncated = run_campaign(
        CampaignConfig(1, 2026, "scalar-control", "two-stage", 15),
        source=CampaignSource(samples),
        executor=execute_control,
        procedure=TwoStageControl(),
    )
    assert truncated.status == "budget_insufficient" and truncated.cost == 10
    print(summarize_procedure_comparison(results))


if __name__ == "__main__":
    main()
