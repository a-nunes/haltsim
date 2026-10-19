import pytest

from sandbox_aero.experiments.campaign_runner import CampaignConfig, run_campaign
from sandbox_aero.experiments.procedure_execution import Observation, SampleInput
from sandbox_aero.sampling.campaign_source import CampaignSource
from sandbox_aero.stopping.naive_fwci_procedure import NaiveFWCIConfig, NaiveFWCIProcedure
from sandbox_aero.stopping.procedures import AcquisitionRequest, ProcedureOutcome


class ControlledProcedure:
    def __init__(self, requests, *, allow_partial=False):
        self.requests = iter(requests)
        self.allow_partial = allow_partial
        self.received = []

    def start(self):
        return AcquisitionRequest(next(self.requests), "stage", self.allow_partial)

    def receive(self, observations):
        self.received.extend(observations)
        count = next(self.requests, None)
        if count is None:
            return ProcedureOutcome(len(self.received), None, None, "control", "done")
        return AcquisitionRequest(count, "stage", self.allow_partial)

    def snapshot(self):
        return ProcedureOutcome(len(self.received), None, None, "control", None)


def source(count):
    return CampaignSource(SampleInput(1, 2026, i, i, -float(i)) for i in range(1, count + 1))


def config(n_max):
    return CampaignConfig(1, 2026, "scalar", "control", n_max)


def execute(sample):
    return Observation(sample, sample.payload, None)


@pytest.mark.parametrize("requests", [(1, 1), (5, 5), (10, 7)])
def test_online_runner_stops_exactly_at_terminal_without_future_calls(requests):
    expected = sum(requests)
    calls = []

    def sentinel(sample):
        assert len(calls) < expected
        calls.append(sample.sample_id)
        return execute(sample)

    procedure = ControlledProcedure(requests)
    inputs = source(expected + 5)
    result = run_campaign(
        config(expected + 5), source=inputs, executor=sentinel, procedure=procedure
    )
    assert result.status == "completed"
    assert result.cost == result.attempted == expected
    assert result.failed_attempts == 0
    assert calls == list(range(1, expected + 1))
    assert inputs.remaining == 5
    assert [event.fulfilled for event in result.events] == list(requests)
    assert len(procedure.received) == expected
    assert result.outcome.stop_reason == "done"


def test_method_terminal_has_precedence_at_cap():
    result = run_campaign(
        config(5), source=source(10), executor=execute, procedure=ControlledProcedure([5])
    )
    assert result.status == "completed"
    assert result.cost == 5


def test_cap_without_terminal_preserves_observed_output():
    procedure = NaiveFWCIProcedure(NaiveFWCIConfig(n_min=50, batch_size=5))
    result = run_campaign(config(10), source=source(20), executor=execute, procedure=procedure)
    assert result.status == "n_max_reached"
    assert result.cost == result.attempted == 10
    assert result.outcome.sample_count == 10
    assert result.outcome.interval is not None
    assert result.outcome.stop_reason is None


@pytest.mark.parametrize(
    ("budget", "available", "status"),
    [(7, 20, "budget_insufficient"), (20, 7, "source_exhausted"), (20, 0, "source_exhausted")],
)
def test_indivisible_nonfitting_request_is_not_silently_cut(budget, available, status):
    procedure = ControlledProcedure([5, 5])
    result = run_campaign(
        config(budget), source=source(available), executor=execute, procedure=procedure
    )
    expected = 5 if available >= 5 else 0
    assert result.status == status
    assert result.cost == result.attempted == expected
    assert result.events[-1].fulfilled == 0
    assert len(procedure.received) == expected


def test_explicitly_partial_request_is_delivered_without_implicit_extra_inspection():
    procedure = ControlledProcedure([5, 5], allow_partial=True)
    result = run_campaign(config(7), source=source(20), executor=execute, procedure=procedure)
    assert result.status == "completed"
    assert result.cost == 7
    assert [event.fulfilled for event in result.events] == [5, 2]
    assert result.outcome.sample_count == 7


def test_execution_failure_retains_successes_and_counts_failed_attempt_separately():
    calls = []
    procedure = ControlledProcedure([5])

    def failing(sample):
        calls.append(sample.sample_id)
        if sample.sample_id == 3:
            raise RuntimeError("scenario failed")
        return execute(sample)

    result = run_campaign(config(10), source=source(10), executor=failing, procedure=procedure)
    assert result.status == "failed"
    assert result.cost == 2
    assert result.attempted == 3
    assert result.failed_attempts == 1
    assert result.events[0].fulfilled == 2
    assert calls == [1, 2, 3]
    assert procedure.received == []
    assert result.outcome.sample_count == 0
    assert result.error == "RuntimeError: scenario failed"


def test_source_campaign_mismatch_is_rejected_before_scenario():
    inputs = CampaignSource([SampleInput(2, 2026, 1, 1, 0)])
    result = run_campaign(
        config(5), source=inputs, executor=execute, procedure=ControlledProcedure([1])
    )
    assert result.status == "failed"
    assert result.cost == result.attempted == 0
    assert "campaign" in result.error


def test_wrong_observation_identity_is_a_failed_attempt():
    def invalid(sample):
        return Observation(SampleInput(1, 2026, 2, 2, 0), 0, None)

    result = run_campaign(
        config(5), source=source(5), executor=invalid, procedure=ControlledProcedure([1])
    )
    assert result.status == "failed"
    assert result.cost == 0
    assert result.attempted == result.failed_attempts == 1


def test_terminal_without_acquisition_executes_nothing():
    class EmptyProcedure(ControlledProcedure):
        def start(self):
            return ProcedureOutcome(0, None, None, "empty", "done")

    result = run_campaign(
        config(5), source=source(5), executor=execute, procedure=EmptyProcedure([])
    )
    assert result.status == "completed"
    assert result.cost == result.attempted == 0
    assert result.events == ()


def test_csv_route_and_naive_procedure_run_online_with_real_cost(tmp_path):
    from sandbox_aero.sampling.campaign_plans import CampaignPlansConfig, write_campaign_plans
    from sandbox_aero.sampling.campaign_source import load_route_campaign_source
    from sandbox_aero.sampling.plans import SamplingPlanConfig
    from sandbox_aero.scenarios.route_execution import execute_route_sample

    path = write_campaign_plans(
        CampaignPlansConfig(1, SamplingPlanConfig("mc", 60, 2026)), tmp_path / "plans"
    )[0]
    inputs = load_route_campaign_source(path)
    calls = []

    def counted(sample):
        calls.append(sample.sample_id)
        return execute_route_sample(sample)

    result = run_campaign(
        CampaignConfig(1, 2026, "route", "naive_fwci", 60),
        source=inputs,
        executor=counted,
        procedure=NaiveFWCIProcedure(NaiveFWCIConfig(n_min=50, batch_size=5, relative_epsilon=1.0)),
    )
    assert result.status == "completed"
    assert result.cost == result.attempted == len(calls) == 50
    assert inputs.remaining == 10
    assert result.outcome.sample_count == 50


@pytest.mark.parametrize("budget", [0, -1, True, 1.5])
def test_invalid_budget_is_rejected_before_execution(budget):
    with pytest.raises(ValueError, match="n_max"):
        config(budget)
