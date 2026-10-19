from statistics import NormalDist

import pytest

from sandbox_aero.experiments.campaign_runner import CampaignConfig, run_campaign
from sandbox_aero.experiments.procedure_execution import Observation, SampleInput
from sandbox_aero.sampling.campaign_source import CampaignSource
from sandbox_aero.stopping.procedures import AcquisitionRequest, ProcedureOutcome
from sandbox_aero.stopping.steland_chang_procedure import StelandChangConfig, StelandChangProcedure


def observations(values, start=1):
    return tuple(
        Observation(SampleInput(1, 2026, i, i, "control"), x, None)
        for i, x in enumerate(values, start)
    )


def config(d=1.0):
    return StelandChangConfig(2, d, 2 * NormalDist().cdf(1) - 1)


def test_three_preliminaries_then_fixed_horizon_without_recalculation():
    procedure = StelandChangProcedure(config())
    assert procedure.start() == AcquisitionRequest(3, "preliminary")
    # s3=2, z/d=1: floor(2)+1=3, not ceil(2).
    assert procedure.receive(observations([98.0, 100.0, 102.0])) == AcquisitionRequest(3, "initial")
    assert procedure.initial_size == 3
    assert procedure.snapshot().estimate is None
    # Unbiased variance of [0,2,4] is 4: floor(4)+1=5.
    assert procedure.receive(observations([0.0, 2.0, 4.0], 4)) == AcquisitionRequest(
        2, "complement"
    )
    assert procedure.target_size == 5
    assert procedure.snapshot().sample_count == 6
    assert procedure.snapshot().estimate == 2.0
    assert procedure.snapshot().interval is None
    result = procedure.receive(observations([1000.0, 1000.0], 7))
    assert isinstance(result, ProcedureOutcome)
    assert result.sample_count == 8
    assert result.estimate == pytest.approx(401.2)
    assert result.interval == pytest.approx((400.2, 402.2))
    assert procedure.target_size == 5  # Final variance must not resize the stage.
    assert "n=5" in result.definition
    with pytest.raises(ValueError, match="nonterminal"):
        procedure.receive(observations([0.0], 9))


def test_no_complement_needed_and_preliminaries_excluded():
    procedure = StelandChangProcedure(config())
    procedure.start()
    assert procedure.receive(observations([100.0] * 3)).count == 2
    result = procedure.receive(observations([10.0, 10.0], 4))
    assert isinstance(result, ProcedureOutcome)
    assert result.sample_count == 5 and result.estimate == 10
    assert result.interval == (9.0, 11.0)


def test_nonfitting_complement_is_not_executed_and_mean_remains_available():
    values = [0.0, 0.0, 0.0, 0.0, 10.0] + [999.0] * 10
    procedure = StelandChangProcedure(config())
    calls = []

    def executor(sample):
        calls.append(sample.sample_id)
        return Observation(sample, sample.payload, None)

    result = run_campaign(
        CampaignConfig(1, 2026, "scalar", "steland_chang", 10),
        source=CampaignSource(SampleInput(1, 2026, i, i, x) for i, x in enumerate(values, 1)),
        executor=executor,
        procedure=procedure,
    )
    assert procedure.target_size == 51
    assert result.status == "budget_insufficient"
    assert result.cost == result.attempted == 5
    assert calls == [1, 2, 3, 4, 5]
    assert result.outcome.estimate == 5.0
    assert result.outcome.interval is None
    assert result.events[-1].fulfilled == 0


def test_rejected_stage_and_identity_leave_state_unchanged():
    procedure = StelandChangProcedure(config())
    with pytest.raises(ValueError, match="started"):
        procedure.receive(observations([0.0] * 3))
    procedure.start()
    before = procedure.snapshot()
    with pytest.raises(ValueError, match="complete"):
        procedure.receive(observations([0.0]))
    assert procedure.snapshot() == before
    procedure.receive(observations([0.0] * 3))
    before = procedure.snapshot()
    with pytest.raises(ValueError, match="ordered"):
        procedure.receive(observations([1.0, 1.0], 2))
    assert procedure.snapshot() == before
    other = StelandChangProcedure(config())
    assert other.snapshot().sample_count == 0


@pytest.mark.parametrize(
    "changes",
    [
        {"minimum_initial_size": 1},
        {"minimum_initial_size": True},
        {"absolute_half_width": 0},
        {"confidence_level": 1},
        {"absolute_half_width": float("nan")},
    ],
)
def test_config_validation(changes):
    kwargs = dict(minimum_initial_size=50, absolute_half_width=22.31214314840166)
    kwargs.update(changes)
    with pytest.raises(ValueError):
        StelandChangConfig(**kwargs)
