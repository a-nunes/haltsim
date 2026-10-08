from random import Random
from statistics import NormalDist

import pytest

from sandbox_aero.experiments.campaign_runner import CampaignConfig, run_campaign
from sandbox_aero.experiments.procedure_execution import Observation, SampleInput
from sandbox_aero.sampling.campaign_source import CampaignSource
from sandbox_aero.stopping.grouped_contrast_procedure import (
    GroupedContrastConfig,
    GroupedContrastProcedure,
)
from sandbox_aero.stopping.procedures import AcquisitionRequest, ProcedureOutcome


def observations(values, start=1):
    return tuple(
        Observation(SampleInput(1, 2026, i, i, "control"), x, None)
        for i, x in enumerate(values, start)
    )


def test_squared_contrasts_normalization_and_group_count_not_global_variance():
    procedure = GroupedContrastProcedure(
        GroupedContrastConfig(2, 3, 1, 2 * NormalDist().cdf(1) - 1)
    )
    assert procedure.start() == AcquisitionRequest(6, "pilot_groups")
    # D1=4, D2=-4; U=(2/3)*16, required groups=32/9>2.
    assert procedure.receive(observations([4.0, 0.0, 0.0, -4.0, 0.0, 0.0])) == AcquisitionRequest(
        3, "group"
    )
    assert procedure.group_count == 2
    assert procedure.scale_estimate == pytest.approx(32 / 3)
    # New zero contrast: U=64/9; g=3>=U/3 -> terminal.
    outcome = procedure.receive(observations([100.0, 100.0, 100.0], 7))
    assert isinstance(outcome, ProcedureOutcome)
    assert procedure.group_count == 3 and outcome.sample_count == 9
    assert procedure.scale_estimate == pytest.approx(64 / 9)
    assert outcome.estimate == pytest.approx(100 / 3)
    assert outcome.interval == pytest.approx((100 / 3 - 1, 100 / 3 + 1))


def test_first_element_role_is_not_reordered_and_group_shift_preserves_scale():
    cfg = GroupedContrastConfig(2, 3, 0.001)
    scales = []
    for values in ([4.0, 0.0, 0.0] * 2, [0.0, 4.0, 0.0] * 2, [104.0, 100.0, 100.0] * 2):
        procedure = GroupedContrastProcedure(cfg)
        procedure.start()
        procedure.receive(observations(values))
        scales.append(procedure.scale_estimate)
    assert scales[0] == pytest.approx(32 / 3)
    assert scales[1] == pytest.approx(8 / 3)
    assert scales[2] == scales[0]


def test_approved_normal_control_matches_independent_group_formula():
    rng = Random(2026)
    values = [rng.gauss(0, 1) for _ in range(1000)]
    z = NormalDist().inv_cdf(0.975)
    d = 0.2
    k = 5
    for g in range(10, 201):
        contrasts = [values[i] - sum(values[i + 1 : i + k]) / (k - 1) for i in range(0, g * k, k)]
        scale = (k - 1) / (k * g) * sum(c * c for c in contrasts)
        if g >= z * z * scale / (k * d * d):
            break
    result = run_campaign(
        CampaignConfig(1, 2026, "normal-control", "grouped_contrast", 1000),
        source=CampaignSource(SampleInput(1, 2026, i, i, x) for i, x in enumerate(values, 1)),
        executor=lambda s: Observation(s, s.payload, None),
        procedure=GroupedContrastProcedure(GroupedContrastConfig(10, 5, d)),
    )
    assert result.status == "completed" and result.cost == g * k
    assert result.outcome.estimate == pytest.approx(sum(values[: g * k]) / (g * k))
    assert [e.fulfilled for e in result.events] == [50] + [5] * (g - 10)


def test_terminal_in_pilot_without_regularizer_and_no_future_receive():
    procedure = GroupedContrastProcedure(GroupedContrastConfig(10, 5, 0.001))
    procedure.start()
    outcome = procedure.receive(observations([10.0] * 50))
    assert isinstance(outcome, ProcedureOutcome) and outcome.sample_count == 50
    with pytest.raises(ValueError, match="nonterminal"):
        procedure.receive(observations([10.0] * 5, 51))


@pytest.mark.parametrize("cap,status", [(51, "budget_insufficient"), (50, "n_max_reached")])
def test_cap_keeps_mean_without_interval(cap, status):
    values = [10.0, 0.0, 0.0, 0.0, 0.0] * 20
    result = run_campaign(
        CampaignConfig(1, 2026, "control", "grouped", cap),
        source=CampaignSource(SampleInput(1, 2026, i, i, x) for i, x in enumerate(values, 1)),
        executor=lambda s: Observation(s, s.payload, None),
        procedure=GroupedContrastProcedure(GroupedContrastConfig(10, 5, 0.001)),
    )
    assert result.status == status and result.cost == 50
    assert result.outcome.estimate == 2.0 and result.outcome.interval is None


def test_invalid_group_or_identity_does_not_contaminate_state():
    cfg = GroupedContrastConfig(2, 3, 0.001)
    procedure = GroupedContrastProcedure(cfg)
    procedure.start()
    with pytest.raises(ValueError, match="complete"):
        procedure.receive(observations([0.0]))
    assert procedure.group_count == 0
    procedure.receive(observations([4.0, 0.0, 0.0] * 2))
    before = procedure.snapshot()
    with pytest.raises(ValueError, match="ordered"):
        procedure.receive(observations([4.0, 0.0, 0.0], 3))
    assert procedure.snapshot() == before and procedure.group_count == 2
    assert GroupedContrastProcedure(cfg).snapshot().sample_count == 0


@pytest.mark.parametrize(
    "changes",
    [
        {"pilot_groups": 1},
        {"group_size": 1},
        {"group_size": True},
        {"absolute_half_width": 0},
        {"confidence_level": 1},
    ],
)
def test_invalid_config_rejected(changes):
    values = dict(pilot_groups=10, group_size=5, absolute_half_width=22.31214314840166)
    values.update(changes)
    with pytest.raises(ValueError):
        GroupedContrastConfig(**values)
