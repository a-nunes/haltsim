from random import Random
from statistics import NormalDist

import pytest

from sandbox_aero.experiments.campaign_runner import CampaignConfig, run_campaign
from sandbox_aero.experiments.procedure_execution import Observation, SampleInput
from sandbox_aero.sampling.campaign_source import CampaignSource
from sandbox_aero.stopping.grouped_variance_procedure import (
    GroupedVarianceConfig,
    GroupedVarianceProcedure,
)
from sandbox_aero.stopping.procedures import AcquisitionRequest, ProcedureOutcome


def observations(values, start=1):
    return tuple(
        Observation(SampleInput(1, 2026, i, i, "control"), x, None)
        for i, x in enumerate(values, start)
    )


def test_scale_equals_all_position_contrasts_not_global_variance():
    groups = [[0.0, 2.0, 4.0], [100.0, 100.0, 100.0]]
    k = 3
    g = 2
    explicit = (
        (k - 1)
        / (g * k * k)
        * sum(
            (group[j] - sum(group[index] for index in range(k) if index != j) / (k - 1)) ** 2
            for group in groups
            for j in range(k)
        )
    )
    procedure = GroupedVarianceProcedure(GroupedVarianceConfig(2, 3, 0.01))
    assert procedure.start() == AcquisitionRequest(6, "pilot_groups")
    assert procedure.receive(observations(sum(groups, []))) == AcquisitionRequest(3, "group")
    assert procedure.scale_estimate == pytest.approx(explicit) == pytest.approx(2.0)
    assert procedure.group_count == 2
    assert procedure.snapshot().estimate == pytest.approx(51)
    assert procedure.snapshot().interval is None


def test_within_group_permutation_invariant_but_regrouping_changes_scale():
    scales = []
    for values in (
        [0.0, 2.0, 4.0, 100.0, 100.0, 100.0],
        [4.0, 0.0, 2.0, 100.0, 100.0, 100.0],
        [0.0, 100.0, 4.0, 2.0, 100.0, 100.0],
    ):
        procedure = GroupedVarianceProcedure(GroupedVarianceConfig(2, 3, 0.01))
        procedure.start()
        procedure.receive(observations(values))
        scales.append(procedure.scale_estimate)
    assert scales[0] == scales[1] and scales[0] != scales[2]


def test_pilot_then_complete_group_and_native_terminal():
    cfg = GroupedVarianceConfig(2, 3, 1, 2 * NormalDist().cdf(1) - 1)
    procedure = GroupedVarianceProcedure(cfg)
    procedure.start()
    # Each group variance12 -> required groups4, so g2 continues.
    assert procedure.receive(observations([0.0, 0.0, 6.0] * 2)) == AcquisitionRequest(3, "group")
    # Additional zero variance makes U8, g3>=8/3.
    outcome = procedure.receive(observations([100.0] * 3, 7))
    assert isinstance(outcome, ProcedureOutcome)
    assert outcome.sample_count == 9 and procedure.group_count == 3
    assert procedure.scale_estimate == 8
    assert outcome.estimate == pytest.approx(312 / 9)
    assert outcome.interval == pytest.approx((312 / 9 - 1, 312 / 9 + 1))
    with pytest.raises(ValueError, match="nonterminal"):
        procedure.receive(observations([0.0] * 3, 10))


def test_normal_control_matches_independent_variances_and_group_boundary():
    rng = Random(2026)
    values = [rng.gauss(0, 1) for _ in range(1000)]
    k = 5
    d = 0.2
    z = NormalDist().inv_cdf(0.975)
    for g in range(10, 201):
        group_scales = []
        for start in range(0, g * k, k):
            group = values[start : start + k]
            avg = sum(group) / k
            group_scales.append(sum((x - avg) ** 2 for x in group) / (k - 1))
        scale = sum(group_scales) / g
        if g >= z * z * scale / (k * d * d):
            break
    result = run_campaign(
        CampaignConfig(1, 2026, "normal-control", "grouped_variance", 1000),
        source=CampaignSource(SampleInput(1, 2026, i, i, x) for i, x in enumerate(values, 1)),
        executor=lambda s: Observation(s, s.payload, None),
        procedure=GroupedVarianceProcedure(GroupedVarianceConfig(10, 5, d)),
    )
    assert result.status == "completed" and result.cost == g * k
    assert result.outcome.estimate == pytest.approx(sum(values[: g * k]) / (g * k))
    assert [e.fulfilled for e in result.events] == [50] + [5] * (g - 10)


@pytest.mark.parametrize("cap,status", [(51, "budget_insufficient"), (50, "n_max_reached")])
def test_interruption_does_not_invent_native_interval(cap, status):
    values = [10.0, 0.0, 0.0, 0.0, 0.0] * 20
    result = run_campaign(
        CampaignConfig(1, 2026, "control", "grouped_variance", cap),
        source=CampaignSource(SampleInput(1, 2026, i, i, x) for i, x in enumerate(values, 1)),
        executor=lambda s: Observation(s, s.payload, None),
        procedure=GroupedVarianceProcedure(GroupedVarianceConfig(10, 5, 0.001)),
    )
    assert result.status == status and result.cost == 50
    assert result.outcome.estimate == 2 and result.outcome.interval is None


def test_invalid_request_and_order_do_not_mutate_state():
    cfg = GroupedVarianceConfig(2, 3, 0.001)
    procedure = GroupedVarianceProcedure(cfg)
    procedure.start()
    with pytest.raises(ValueError, match="complete"):
        procedure.receive(observations([0.0]))
    assert procedure.group_count == 0
    procedure.receive(observations([0.0, 2.0, 4.0] * 2))
    before = procedure.snapshot()
    with pytest.raises(ValueError, match="ordered"):
        procedure.receive(observations([0.0, 2.0, 4.0], 3))
    assert procedure.snapshot() == before
    assert GroupedVarianceProcedure(cfg).snapshot().sample_count == 0


@pytest.mark.parametrize(
    "changes",
    [
        {"pilot_groups": 1},
        {"group_size": True},
        {"absolute_half_width": 0},
        {"confidence_level": 1},
    ],
)
def test_invalid_config_rejected(changes):
    values = dict(pilot_groups=10, group_size=5, absolute_half_width=22.31214314840166)
    values.update(changes)
    with pytest.raises(ValueError):
        GroupedVarianceConfig(**values)
