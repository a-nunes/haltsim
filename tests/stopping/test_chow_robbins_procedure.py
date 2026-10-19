from statistics import NormalDist

import pytest

from sandbox_aero.experiments.campaign_runner import CampaignConfig, run_campaign
from sandbox_aero.experiments.procedure_execution import Observation, SampleInput
from sandbox_aero.sampling.campaign_source import CampaignSource
from sandbox_aero.stopping.chow_robbins_procedure import ChowRobbinsConfig, ChowRobbinsProcedure
from sandbox_aero.stopping.procedures import AcquisitionRequest, ProcedureOutcome


def observations(values, *, start=1, campaign_id=1):
    return tuple(
        Observation(SampleInput(campaign_id, 2026, i, i, "control"), value, None)
        for i, value in enumerate(values, start)
    )


def test_zero_variance_regularizer_prevents_early_stop_and_stops_at_inclusive_boundary():
    # z=1 and d=1/3 give w=9: with s²=0, n²>=9 first holds at n=3.
    procedure = ChowRobbinsProcedure(ChowRobbinsConfig(2, 1 / 3, 2 * NormalDist().cdf(1) - 1))
    assert procedure.start() == AcquisitionRequest(2, "pilot")
    assert procedure.receive(observations([10.0, 10.0])) == AcquisitionRequest(1, "sequential")
    assert procedure.snapshot().interval is None
    outcome = procedure.receive(observations([10.0], start=3))
    assert isinstance(outcome, ProcedureOutcome)
    assert outcome.sample_count == 3
    assert outcome.estimate == 10.0
    assert outcome.interval == pytest.approx((10 - 1 / 3, 10 + 1 / 3))
    assert outcome.stop_reason == "absolute_width_reached"
    with pytest.raises(ValueError, match="nonterminal"):
        procedure.receive(observations([10.0], start=4))


def test_nonconstant_sequence_matches_independent_formula_at_every_unit_checkpoint():
    values = [0.0, 2.0, 1.0, 1.0, 1.0, 1.0]
    confidence = 0.95
    d = 1.0
    z = NormalDist().inv_cdf(0.975)
    procedure = ChowRobbinsProcedure(ChowRobbinsConfig(2, d, confidence))
    procedure.start()
    expected_stop = None
    for n in range(2, len(values) + 1):
        prefix = values[:n]
        estimate = sum(prefix) / n
        s2 = sum((x - estimate) ** 2 for x in prefix) / (n - 1)
        meets = n >= z * z * (s2 + 1 / n) / (d * d)
        batch = prefix if n == 2 else [prefix[-1]]
        action = procedure.receive(observations(batch, start=1 if n == 2 else n))
        assert procedure.snapshot().estimate == pytest.approx(estimate)
        assert isinstance(action, ProcedureOutcome) == meets
        if meets:
            expected_stop = n
            assert action.interval == pytest.approx((estimate - d, estimate + d))
            break
    # At n=4: s²=2/3 and w*(s²+1/4)=3.520..., below 4.
    assert expected_stop == 4


def test_pilot_can_be_terminal_and_state_is_local():
    config = ChowRobbinsConfig(50, 22.31214314840166)
    first, second = ChowRobbinsProcedure(config), ChowRobbinsProcedure(config)
    first.start()
    assert isinstance(first.receive(observations([1000.0] * 50)), ProcedureOutcome)
    assert second.snapshot().sample_count == 0
    second.start()
    before = second.snapshot()
    with pytest.raises(ValueError, match="complete"):
        second.receive(observations([1000.0]))
    assert second.snapshot() == before


def test_rejected_identity_does_not_contaminate_state():
    procedure = ChowRobbinsProcedure(ChowRobbinsConfig(2, 0.001))
    with pytest.raises(ValueError, match="started"):
        procedure.receive(observations([0.0, 2.0]))
    procedure.start()
    with pytest.raises(ValueError, match="already started"):
        procedure.start()
    procedure.receive(observations([0.0, 2.0]))
    before = procedure.snapshot()
    for invalid in (observations([1.0], start=2), observations([1.0], start=3, campaign_id=2)):
        with pytest.raises(ValueError, match="ordered"):
            procedure.receive(invalid)
        assert procedure.snapshot() == before
    assert isinstance(procedure.receive(observations([1.0], start=3)), AcquisitionRequest)


def test_cap_retains_mean_without_inventing_native_interval(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    samples = tuple(SampleInput(1, 2026, i, i, float(i)) for i in range(1, 301))
    result = run_campaign(
        CampaignConfig(1, 2026, "scalar", "chow_robbins", 300),
        source=CampaignSource(samples),
        executor=lambda s: Observation(s, s.payload, None),
        procedure=ChowRobbinsProcedure(ChowRobbinsConfig(50, 0.001)),
    )
    assert result.status == "n_max_reached"
    assert result.cost == result.attempted == 300
    assert result.outcome.estimate == pytest.approx(150.5)
    assert result.outcome.interval is None and result.outcome.stop_reason is None
    assert [event.fulfilled for event in result.events] == [50] + [1] * 250
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize(
    "changes",
    [
        {"pilot_size": 1},
        {"pilot_size": True},
        {"absolute_half_width": 0},
        {"absolute_half_width": float("nan")},
        {"confidence_level": 1},
        {"confidence_level": False},
    ],
)
def test_invalid_config_is_rejected(changes):
    settings = dict(pilot_size=50, absolute_half_width=22.31214314840166)
    settings.update(changes)
    with pytest.raises(ValueError):
        ChowRobbinsConfig(**settings)
