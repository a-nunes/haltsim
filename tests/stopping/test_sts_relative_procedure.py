from math import sqrt
from random import Random

import pytest

from sandbox_aero.experiments.campaign_runner import CampaignConfig, run_campaign
from sandbox_aero.experiments.procedure_execution import Observation, SampleInput
from sandbox_aero.sampling.campaign_source import CampaignSource
from sandbox_aero.stopping.procedures import AcquisitionRequest, ProcedureOutcome
from sandbox_aero.stopping.sts_relative_procedure import STSRelativeConfig, STSRelativeProcedure


def observations(values, start=1):
    return tuple(
        Observation(SampleInput(1, 2026, i, i, "control"), x, None)
        for i, x in enumerate(values, start)
    )


def test_approved_initial_minimum_and_terminal_multiplicative_interval():
    cfg = STSRelativeConfig(0.02, 0.725)
    assert cfg.first_checkpoint == 230
    procedure = STSRelativeProcedure(cfg)
    assert procedure.start() == AcquisitionRequest(230, "initial_sts")
    outcome = procedure.receive(observations([100.0] * 230))
    assert isinstance(outcome, ProcedureOutcome)
    assert outcome.sample_count == 230 and outcome.interval == (98.0, 102.0)
    assert procedure.scale_estimate == 0
    with pytest.raises(ValueError, match="nonterminal"):
        procedure.receive(observations([100.0] * 10, 231))


def test_equal_prefix_repartition_and_native_scale_not_global_variance():
    procedure = STSRelativeProcedure(STSRelativeConfig(0.02, 0.725))
    procedure.start()
    values = [float(i + 1) for i in range(230)]
    assert isinstance(procedure.receive(observations(values)), AcquisitionRequest)
    added = [1000.0] * 10
    values += added
    assert procedure.receive(observations(added, 231)) == AcquisitionRequest(10, "sts_checkpoint")
    avg = sum(values) / 240
    means = [sum(values[i * 24 : (i + 1) * 24]) / 24 for i in range(10)]
    expected = sqrt(sum((x - avg) ** 2 for x in means) / 90)
    assert procedure.scale_estimate == pytest.approx(expected)
    assert procedure.snapshot().estimate == pytest.approx(avg)
    assert procedure.snapshot().interval is None


def test_strict_boundary_does_not_stop_on_equality():
    # n=10, epsilon=.5. Choose offsets producing u*S=epsilon*mean=0.5.
    cfg = STSRelativeConfig(0.5, 0.725)
    assert cfg.first_checkpoint == 10
    offset = 0.5 / cfg.critical_value * sqrt(90 / 10)
    values = [1 - offset] * 5 + [1 + offset] * 5
    procedure = STSRelativeProcedure(cfg)
    procedure.start()
    # Use actual computed scale to create exact arithmetic boundary by scaling
    # critical_value is fixed: near-boundary behavior checked by controlled constant target.
    from dataclasses import replace

    scale = sqrt(sum((x - 1) ** 2 for x in values) / 90)
    epsilon = cfg.critical_value * scale
    cfg = replace(cfg, relative_epsilon=epsilon)
    procedure = STSRelativeProcedure(cfg)
    procedure.start()
    assert isinstance(procedure.receive(observations(values)), AcquisitionRequest)


@pytest.mark.parametrize("value", [0.0, -100.0])
def test_nonpositive_mean_stays_inconclusive_without_interval(value):
    procedure = STSRelativeProcedure(STSRelativeConfig(0.02, 0.725))
    procedure.start()
    action = procedure.receive(observations([value] * 230))
    assert isinstance(action, AcquisitionRequest)
    assert "nonpositive_mean" in procedure.snapshot().definition
    assert procedure.snapshot().interval is None


@pytest.mark.parametrize(
    "cap,status,cost", [(200, "budget_insufficient", 0), (300, "n_max_reached", 300)]
)
def test_budget_preserves_eligible_checkpoints_without_invented_output(cap, status, cost):
    result = run_campaign(
        CampaignConfig(1, 2026, "scalar", "sts", cap),
        source=CampaignSource(SampleInput(1, 2026, i, i, float(i)) for i in range(1, 301)),
        executor=lambda s: Observation(s, s.payload, None),
        procedure=STSRelativeProcedure(STSRelativeConfig(0.02, 0.725)),
    )
    assert result.status == status and result.cost == cost
    assert result.outcome.interval is None
    if cost:
        assert [e.fulfilled for e in result.events] == [230] + [10] * 7


def test_iid_control_matches_independent_batch_scale_and_first_hit():
    rng = Random(2026)
    values = [rng.gauss(100, 10) for _ in range(300)]
    cfg = STSRelativeConfig(0.02, 0.725)
    expected = None
    for n in range(230, 301, 10):
        avg = sum(values[:n]) / n
        b = n // 10
        means = [sum(values[i * b : (i + 1) * b]) / b for i in range(10)]
        scale = sqrt(sum((x - avg) ** 2 for x in means) / 90)
        if 3.45 * scale < 0.02 * avg:
            expected = n
            break
    result = run_campaign(
        CampaignConfig(1, 2026, "iid-control", "sts", 300),
        source=CampaignSource(SampleInput(1, 2026, i, i, x) for i, x in enumerate(values, 1)),
        executor=lambda s: Observation(s, s.payload, None),
        procedure=STSRelativeProcedure(cfg),
    )
    assert result.cost == (expected if expected else 300)
    assert result.status == ("completed" if expected else "n_max_reached")


def test_rejected_checkpoint_does_not_change_state():
    cfg = STSRelativeConfig(0.02, 0.725)
    procedure = STSRelativeProcedure(cfg)
    procedure.start()
    with pytest.raises(ValueError, match="complete"):
        procedure.receive(observations([100.0]))
    assert procedure.snapshot().sample_count == 0
    procedure.receive(observations(list(range(1, 231))))
    before = procedure.snapshot()
    with pytest.raises(ValueError, match="ordered"):
        procedure.receive(observations([100.0] * 10, 1))
    assert procedure.snapshot() == before
    assert STSRelativeProcedure(cfg).snapshot().sample_count == 0


@pytest.mark.parametrize(
    "changes",
    [
        {"batch_count": 2},
        {"critical_value": 2.26},
        {"confidence_level": 0.9},
        {"relative_epsilon": 0},
        {"beta": 0.5},
        {"beta": 1},
    ],
)
def test_invalid_or_uncalibrated_config_rejected(changes):
    settings = dict(relative_epsilon=0.02, beta=0.725)
    settings.update(changes)
    with pytest.raises(ValueError):
        STSRelativeConfig(**settings)
