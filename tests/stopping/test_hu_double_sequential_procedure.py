from random import Random
from statistics import NormalDist

import pytest

from sandbox_aero.experiments.campaign_runner import CampaignConfig, run_campaign
from sandbox_aero.experiments.procedure_execution import Observation, SampleInput
from sandbox_aero.sampling.campaign_source import CampaignSource
from sandbox_aero.stopping.hu_double_sequential_procedure import (
    HuDoubleSequentialConfig,
    HuDoubleSequentialProcedure,
)
from sandbox_aero.stopping.procedures import AcquisitionRequest, ProcedureOutcome


def observations(values, start=1):
    return tuple(
        Observation(SampleInput(1, 2026, i, i, "control"), x, None)
        for i, x in enumerate(values, start)
    )


def config():
    return HuDoubleSequentialConfig(5, 2, 0.5, 1, 2 * NormalDist().cdf(1) - 1)


def test_group_transition_then_unit_recalculation_never_returns_to_groups():
    procedure = HuDoubleSequentialProcedure(config())
    assert procedure.start() == AcquisitionRequest(5, "pilot")
    assert procedure.receive(observations([-10.0, 0.0, 0.0, 0.0, 10.0])) == AcquisitionRequest(
        2, "group"
    )
    for start in (6, 8):
        assert procedure.receive(observations([0.0, 0.0], start)) == AcquisitionRequest(2, "group")
    assert procedure.receive(observations([0.0, 0.0], 10)) == AcquisitionRequest(1, "unit")
    # Huge new variance must not return the method to grouped acquisition.
    assert procedure.receive(observations([1000.0], 12)) == AcquisitionRequest(1, "unit")
    assert procedure.snapshot().interval is None


def test_final_condition_checked_in_transition_without_extra_call():
    procedure = HuDoubleSequentialProcedure(config())
    procedure.start()
    outcome = procedure.receive(observations([10.0] * 5))
    assert isinstance(outcome, ProcedureOutcome)
    assert outcome.sample_count == 5 and outcome.interval == (9.0, 11.0)
    with pytest.raises(ValueError, match="nonterminal"):
        procedure.receive(observations([10.0], 6))


def test_normal_control_matches_independent_two_boundary_calculation():
    rng = Random(2026)
    values = [rng.gauss(0, 1) for _ in range(1000)]
    settings = HuDoubleSequentialConfig(51, 5, 0.5, 0.2)
    weight = (NormalDist().inv_cdf(0.975) / 0.2) ** 2
    n = 51
    unit = False
    while True:
        avg = sum(values[:n]) / n
        s2 = sum((x - avg) ** 2 for x in values[:n]) / (n - 1)
        unit = unit or n >= 0.5 * weight * s2
        if unit and n >= weight * s2:
            break
        n += 1 if unit else 5
    calls = []

    def executor(s):
        calls.append(s.sample_id)
        return Observation(s, s.payload, None)

    result = run_campaign(
        CampaignConfig(1, 2026, "normal-control", "hu-double", 1000),
        source=CampaignSource(SampleInput(1, 2026, i, i, x) for i, x in enumerate(values, 1)),
        executor=executor,
        procedure=HuDoubleSequentialProcedure(settings),
    )
    assert result.status == "completed" and result.cost == len(calls) == n
    assert result.outcome.estimate == pytest.approx(sum(values[:n]) / n)
    assert result.outcome.interval[1] - result.outcome.interval[0] == pytest.approx(0.4)
    assert any(e.request.phase == "group" for e in result.events)
    assert any(e.request.phase == "unit" for e in result.events)


@pytest.mark.parametrize(
    "cap,status,cost", [(6, "budget_insufficient", 5), (12, "n_max_reached", 12)]
)
def test_nonfitting_group_or_unit_cap_retains_only_available_output(cap, status, cost):
    values = [-10.0, 0.0, 0.0, 0.0, 10.0] + [0.0] * 20
    result = run_campaign(
        CampaignConfig(1, 2026, "scalar", "hu-double", cap),
        source=CampaignSource(SampleInput(1, 2026, i, i, x) for i, x in enumerate(values, 1)),
        executor=lambda s: Observation(s, s.payload, None),
        procedure=HuDoubleSequentialProcedure(config()),
    )
    assert result.status == status and result.cost == cost
    assert result.outcome.interval is None


def test_invalid_acquisition_does_not_mutate_state():
    procedure = HuDoubleSequentialProcedure(config())
    with pytest.raises(ValueError, match="started"):
        procedure.receive(observations([0.0] * 5))
    procedure.start()
    with pytest.raises(ValueError, match="already started"):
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
    assert HuDoubleSequentialProcedure(config()).snapshot().sample_count == 0


@pytest.mark.parametrize(
    "changes",
    [
        {"pilot_size": 50},
        {"group_size": 1},
        {"rho": 0},
        {"rho": 1},
        {"absolute_half_width": 0},
        {"confidence_level": 1},
    ],
)
def test_invalid_branch_rejected(changes):
    settings = dict(pilot_size=51, group_size=5, rho=0.5, absolute_half_width=22.31214314840166)
    settings.update(changes)
    with pytest.raises(ValueError):
        HuDoubleSequentialConfig(**settings)
