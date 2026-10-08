import pytest

from sandbox_aero.experiments.campaign_runner import CampaignConfig, run_campaign
from sandbox_aero.experiments.procedure_execution import Observation, SampleInput
from sandbox_aero.sampling.campaign_source import CampaignSource
from sandbox_aero.stopping.asapy_inspired_procedure import (
    AsapyInspiredConfig,
    AsapyInspiredProcedure,
)
from sandbox_aero.stopping.confirmed_fwci_procedure import (
    ConfirmedFWCIConfig,
    ConfirmedFWCIProcedure,
)
from sandbox_aero.stopping.contracts import StoppingConfig
from sandbox_aero.stopping.criteria import evaluate_stopping_checkpoint
from sandbox_aero.stopping.procedures import AcquisitionRequest, ProcedureOutcome
from sandbox_aero.stopping.statistics import calculate_checkpoint_evidence


def observations(values, start=1):
    return tuple(
        Observation(SampleInput(1, 2026, i, i, "control"), x, None)
        for i, x in enumerate(values, start)
    )


def test_confirmed_requires_consecutive_hits_and_resets_with_miss():
    procedure = ConfirmedFWCIProcedure(ConfirmedFWCIConfig(2, 2, 0.02, 0.95, 2))
    procedure.start()
    assert isinstance(procedure.receive(observations([100.0, 100.0])), AcquisitionRequest)
    assert procedure.confirmation_count == 1
    assert isinstance(procedure.receive(observations([0.0, 200.0], 3)), AcquisitionRequest)
    assert procedure.confirmation_count == 0
    assert ConfirmedFWCIProcedure(procedure.config).confirmation_count == 0
    other = ConfirmedFWCIProcedure(ConfirmedFWCIConfig(2, 2, 0.02, 0.95, 2))
    other.start()
    other.receive(observations([100.0, 100.0]))
    outcome = other.receive(observations([100.0, 100.0], 3))
    assert isinstance(outcome, ProcedureOutcome) and other.confirmation_count == 2
    assert outcome.stop_reason == "confirmed_fwci_reached"


def test_asapy_needs_previous_and_both_stable_statistics():
    procedure = AsapyInspiredProcedure(AsapyInspiredConfig(2, 2, 0.02))
    procedure.start()
    assert isinstance(procedure.receive(observations([99.0, 101.0])), AcquisitionRequest)
    # Mean stays100 but deviation jumps; must continue.
    assert isinstance(procedure.receive(observations([0.0, 200.0], 3)), AcquisitionRequest)
    assert procedure.snapshot().estimate == 100
    assert procedure.snapshot().stop_reason is None


def test_asapy_zero_deviation_denominator_is_unavailable_not_stable():
    procedure = AsapyInspiredProcedure(AsapyInspiredConfig(2, 2, 0.02))
    procedure.start()
    procedure.receive(observations([100.0, 100.0]))
    assert isinstance(procedure.receive(observations([100.0, 100.0], 3)), AcquisitionRequest)


@pytest.mark.parametrize("method", ["confirmed_fwci", "asapy_relative_change"])
def test_online_decisions_match_legacy_accumulated_checkpoints(method):
    values = [99.0, 101.0, 99.0, 101.0, 99.0, 101.0, 99.0, 101.0]
    if method == "confirmed_fwci":
        procedure = ConfirmedFWCIProcedure(ConfirmedFWCIConfig(4, 2, 0.5, 0.95, 2))
    else:
        procedure = AsapyInspiredProcedure(AsapyInspiredConfig(4, 2, 0.5))
    config = StoppingConfig(
        method=method, n_min=4, n_max=100, relative_epsilon=0.5, asapy_threshold=0.5
    )
    procedure.start()
    previous = None
    confirmations = 0
    for n in range(2, len(values) + 1, 2):
        evidence = calculate_checkpoint_evidence(
            values[:n],
            previous_mean_estimate=previous.mean_estimate if previous else None,
            previous_standard_deviation=previous.standard_deviation if previous else None,
        )
        legacy = evaluate_stopping_checkpoint(
            config, evidence, prior_confirmation_count=confirmations
        )
        action = procedure.receive(observations(values[n - 2 : n], n - 1))
        assert isinstance(action, ProcedureOutcome) == legacy.should_stop
        assert procedure.snapshot().interval == pytest.approx(
            (evidence.ci_lower, evidence.ci_upper)
        )
        previous = evidence
        confirmations = legacy.confirmation_count
        if legacy.should_stop:
            assert action.stop_reason == legacy.stop_reason
            break
    else:
        raise AssertionError("controlled sequence must stop")


def test_confirmed_terminal_at_cap_has_precedence():
    result = run_campaign(
        CampaignConfig(1, 2026, "control", "confirmed", 4),
        source=CampaignSource(SampleInput(1, 2026, i, i, 100.0) for i in range(1, 9)),
        executor=lambda s: Observation(s, s.payload, None),
        procedure=ConfirmedFWCIProcedure(ConfirmedFWCIConfig(2, 2, 0.02, 0.95, 2)),
    )
    assert result.status == "completed" and result.cost == 4


@pytest.mark.parametrize(
    "factory",
    [
        lambda: ConfirmedFWCIProcedure(ConfirmedFWCIConfig(50, 5)),
        lambda: AsapyInspiredProcedure(AsapyInspiredConfig(50, 5)),
    ],
)
def test_rejected_input_does_not_update_local_state(factory):
    procedure = factory()
    procedure.start()
    before = procedure.snapshot()
    with pytest.raises(ValueError, match="complete"):
        procedure.receive(observations([100.0]))
    assert procedure.snapshot() == before


@pytest.mark.parametrize(
    "factory",
    [
        lambda: ConfirmedFWCIConfig(50, 5, k_confirm=0),
        lambda: AsapyInspiredConfig(50, 5, asapy_threshold=0),
    ],
)
def test_invalid_settings_rejected(factory):
    with pytest.raises(ValueError):
        factory()
