from math import sqrt
from statistics import NormalDist

import pytest

from sandbox_aero.experiments.campaign_runner import CampaignConfig, run_campaign
from sandbox_aero.experiments.procedure_execution import Observation, SampleInput
from sandbox_aero.sampling.campaign_source import CampaignSource
from sandbox_aero.stopping.procedures import AcquisitionRequest, ProcedureOutcome
from sandbox_aero.stopping.relative_magnitude_procedure import (
    RelativeMagnitudeConfig,
    RelativeMagnitudeProcedure,
)


def observations(values, start=1):
    return tuple(
        Observation(SampleInput(1, 2026, i, i, "control"), x, None)
        for i, x in enumerate(values, start)
    )


def test_safeguard_blocks_zero_variance_until_boundary_and_not_in_interval():
    procedure = RelativeMagnitudeProcedure(RelativeMagnitudeConfig(2, 1, 0.25))
    procedure.start()
    assert isinstance(procedure.receive(observations([1.0])), AcquisitionRequest)
    assert isinstance(procedure.receive(observations([1.0], 2)), AcquisitionRequest)
    assert isinstance(procedure.receive(observations([1.0], 3)), AcquisitionRequest)
    result = procedure.receive(observations([1.0], 4))
    assert isinstance(result, ProcedureOutcome) and result.sample_count == 4
    assert result.interval == (1.0, 1.0)  # safeguard isn't uncertainty width.


def test_full_width_and_normal_interval_match_independent_formula():
    values = [99.0, 101.0, 100.0, 100.0, 100.0]
    avg = sum(values) / 5
    s2 = sum((x - avg) ** 2 for x in values) / 4
    h = NormalDist().inv_cdf(0.975) * sqrt(s2 / 5)
    boundary = (2 * h + 1 / 5) / abs(avg)
    for epsilon, terminal in ((boundary, True), (boundary / 2, False)):
        procedure = RelativeMagnitudeProcedure(RelativeMagnitudeConfig(5, 5, epsilon))
        procedure.start()
        action = procedure.receive(observations(values))
        assert isinstance(action, ProcedureOutcome) == terminal
        assert procedure.snapshot().interval == pytest.approx((avg - h, avg + h))


def test_minimum50_and_negative_mean_magnitude_without_io(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    procedure = RelativeMagnitudeProcedure(RelativeMagnitudeConfig(50, 5, 0.04))
    procedure.start()
    for start in range(1, 46, 5):
        assert isinstance(procedure.receive(observations([-100.0] * 5, start)), AcquisitionRequest)
    outcome = procedure.receive(observations([-100.0] * 5, 46))
    assert isinstance(outcome, ProcedureOutcome) and outcome.estimate == -100
    assert list(tmp_path.iterdir()) == []
    with pytest.raises(ValueError, match="nonterminal"):
        procedure.receive(observations([-100.0] * 5, 51))


def test_zero_target_and_cap_preserve_observed_interval_without_success():
    result = run_campaign(
        CampaignConfig(1, 2026, "scalar", "relative_magnitude", 10),
        source=CampaignSource(SampleInput(1, 2026, i, i, 0.0) for i in range(1, 11)),
        executor=lambda s: Observation(s, s.payload, None),
        procedure=RelativeMagnitudeProcedure(RelativeMagnitudeConfig(2, 2, 0.04)),
    )
    assert result.status == "n_max_reached" and result.cost == 10
    assert result.outcome.interval == (0.0, 0.0) and result.outcome.stop_reason is None


def test_rejected_batch_does_not_contaminate_instance():
    config = RelativeMagnitudeConfig(50, 5, 0.04)
    procedure = RelativeMagnitudeProcedure(config)
    procedure.start()
    with pytest.raises(ValueError, match="complete"):
        procedure.receive(observations([1.0]))
    assert procedure.snapshot().sample_count == 0
    assert RelativeMagnitudeProcedure(config).snapshot().sample_count == 0


@pytest.mark.parametrize(
    "changes",
    [
        {"n_min": 1},
        {"batch_size": True},
        {"relative_width": 0},
        {"relative_width": float("nan")},
        {"confidence_level": 1},
    ],
)
def test_invalid_config_rejected(changes):
    settings = dict(n_min=50, batch_size=5, relative_width=0.04)
    settings.update(changes)
    with pytest.raises(ValueError):
        RelativeMagnitudeConfig(**settings)
