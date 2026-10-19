from math import ceil
from random import Random
from statistics import NormalDist

import pytest

from sandbox_aero.experiments.campaign_runner import CampaignConfig, run_campaign
from sandbox_aero.experiments.procedure_execution import Observation, SampleInput
from sandbox_aero.sampling.campaign_source import CampaignSource
from sandbox_aero.stopping.hu_multistage_procedure import HuMultistageConfig, HuMultistageProcedure
from sandbox_aero.stopping.procedures import AcquisitionRequest, ProcedureOutcome


def observations(values, start=1):
    return tuple(
        Observation(SampleInput(1, 2026, i, i, "control"), x, None)
        for i, x in enumerate(values, start)
    )


def test_pilot_groups_then_frozen_complement_match_manual_formula():
    config = HuMultistageConfig(5, 2, 0.5, 1, 2 * NormalDist().cdf(1) - 1)
    procedure = HuMultistageProcedure(config)
    assert procedure.start() == AcquisitionRequest(5, "pilot")
    # s²=50, w=1: pilot 5 < .5*50, then group of 2.
    assert procedure.receive(observations([-10.0, 0.0, 0.0, 0.0, 10.0])) == AcquisitionRequest(
        2, "group"
    )
    assert procedure.target_size is None
    # At n=7 s²=200/6; n<16.666..., still group.
    assert procedure.receive(observations([0.0, 0.0], 6)) == AcquisitionRequest(2, "group")
    # Continue until n=11: s²=20, 11>=10; target ceil(20+6)=26.
    assert procedure.receive(observations([0.0, 0.0], 8)) == AcquisitionRequest(2, "group")
    action = procedure.receive(observations([0.0, 0.0], 10))
    assert config.epsilon == pytest.approx(6)
    assert action == AcquisitionRequest(15, "complement")
    assert procedure.target_size == 26
    result = procedure.receive(observations([1000.0] * 15, 12))
    assert isinstance(result, ProcedureOutcome)
    assert result.sample_count == 26
    assert result.estimate == pytest.approx(15000 / 26)
    assert procedure.target_size == 26  # No redimensioning with final variance.
    assert result.interval == pytest.approx((15000 / 26 - 1, 15000 / 26 + 1))


def test_integer_horizon_uses_ceil_not_floor_plus_one():
    config = HuMultistageConfig(5, 2, 0.5, 1, 2 * NormalDist().cdf(1) - 1)
    procedure = HuMultistageProcedure(config)
    procedure.start()
    assert procedure.receive(observations([10.0] * 5)) == AcquisitionRequest(1, "complement")
    assert procedure.target_size == 6
    assert isinstance(procedure.receive(observations([10.0], 6)), ProcedureOutcome)


def test_approved_p5_normal_control_matches_independent_sequential_calculation():
    rng = Random(2026)
    values = [rng.gauss(0, 1) for _ in range(1000)]
    config = HuMultistageConfig(51, 5, 0.5, 0.2)
    z = NormalDist().inv_cdf(0.975)
    for t in range(51, 1001, 5):
        avg = sum(values[:t]) / t
        s2 = sum((x - avg) ** 2 for x in values[:t]) / (t - 1)
        if t >= 0.5 * z * z * s2 / (0.2**2):
            target = max(t, ceil(z * z * s2 / (0.2**2) + (z * z + 5)))
            break
    calls = []

    def executor(sample):
        calls.append(sample.sample_id)
        return Observation(sample, sample.payload, None)

    result = run_campaign(
        CampaignConfig(1, 2026, "normal-control", "hu_multistage", 1000),
        source=CampaignSource(SampleInput(1, 2026, i, i, x) for i, x in enumerate(values, 1)),
        executor=executor,
        procedure=HuMultistageProcedure(config),
    )
    assert result.status == "completed"
    assert result.cost == target == len(calls)
    assert result.outcome.estimate == pytest.approx(sum(values[:target]) / target)
    assert result.outcome.interval[1] - result.outcome.interval[0] == pytest.approx(0.4)


def test_budget_refuses_nonfitting_complement_without_native_interval():
    config = HuMultistageConfig(5, 2, 0.5, 1, 2 * NormalDist().cdf(1) - 1)
    result = run_campaign(
        CampaignConfig(1, 2026, "scalar", "hu", 5),
        source=CampaignSource(SampleInput(1, 2026, i, i, 10.0) for i in range(1, 11)),
        executor=lambda s: Observation(s, s.payload, None),
        procedure=HuMultistageProcedure(config),
    )
    assert result.status == "n_max_reached"
    assert result.cost == 5 and result.outcome.interval is None


def test_rejected_batch_and_order_do_not_contaminate_instance():
    procedure = HuMultistageProcedure(HuMultistageConfig(5, 2, 0.5, 1))
    procedure.start()
    before = procedure.snapshot()
    with pytest.raises(ValueError, match="complete"):
        procedure.receive(observations([0.0]))
    assert procedure.snapshot() == before
    procedure.receive(observations([-10.0, 0.0, 0.0, 0.0, 10.0]))
    before = procedure.snapshot()
    with pytest.raises(ValueError, match="ordered"):
        procedure.receive(observations([0.0, 0.0], 3))
    assert procedure.snapshot() == before
    assert HuMultistageProcedure(procedure.config).snapshot().sample_count == 0


@pytest.mark.parametrize(
    "changes",
    [
        {"pilot_size": 50},
        {"group_size": 0},
        {"rho": 0},
        {"rho": 1.1},
        {"absolute_half_width": 0},
        {"confidence_level": 1},
    ],
)
def test_config_rejects_invalid_branch(changes):
    values = dict(pilot_size=51, group_size=5, rho=0.5, absolute_half_width=22.31214314840166)
    values.update(changes)
    with pytest.raises(ValueError):
        HuMultistageConfig(**values)
