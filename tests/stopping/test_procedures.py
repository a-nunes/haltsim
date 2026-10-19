import pytest

from sandbox_aero.experiments.procedure_execution import Observation, SampleInput
from sandbox_aero.stopping.contracts import (
    STOP_REASON_FWCI_TOLERANCE_REACHED,
    STOPPING_METHOD_NAIVE_FWCI,
    StoppingConfig,
)
from sandbox_aero.stopping.criteria import evaluate_naive_fwci_checkpoint, fwci_precision_is_reached
from sandbox_aero.stopping.naive_fwci_procedure import NaiveFWCIConfig, NaiveFWCIProcedure
from sandbox_aero.stopping.procedures import AcquisitionRequest, ProcedureOutcome
from sandbox_aero.stopping.statistics import calculate_checkpoint_evidence


def observations(values, *, start=1, campaign_id=1):
    return tuple(
        Observation(
            sample=SampleInput(campaign_id, 2026, i, i, "scalar"),
            response=value,
            diagnostics=None,
        )
        for i, value in enumerate(values, start)
    )


def test_naive_procedure_preserves_batches_eligibility_and_native_output_without_io(
    tmp_path, monkeypatch
):
    monkeypatch.chdir(tmp_path)
    procedure = NaiveFWCIProcedure(NaiveFWCIConfig(n_min=50, batch_size=5))
    assert procedure.start() == AcquisitionRequest(5, "eligibility")
    for start in range(1, 46, 5):
        assert procedure.receive(observations([100.0] * 5, start=start)) == AcquisitionRequest(
            5, "eligibility"
        )
    outcome = procedure.receive(observations([100.0] * 5, start=46))
    assert isinstance(outcome, ProcedureOutcome)
    assert outcome.sample_count == 50
    assert outcome.estimate == pytest.approx(100.0)
    assert outcome.interval == pytest.approx((100.0, 100.0))
    assert outcome.stop_reason == STOP_REASON_FWCI_TOLERANCE_REACHED
    assert procedure.snapshot() == outcome
    assert list(tmp_path.iterdir()) == []
    with pytest.raises(ValueError, match="nonterminal"):
        procedure.receive(observations([100.0] * 5, start=51))


def test_procedure_matches_legacy_checkpoints_but_does_not_own_cap():
    config = NaiveFWCIConfig(n_min=5, batch_size=5)
    procedure = NaiveFWCIProcedure(config)
    procedure.start()
    values = [1.0, 100.0, 1.0, 100.0, 1.0] * 60
    legacy = StoppingConfig(method=STOPPING_METHOD_NAIVE_FWCI, n_min=5, n_max=300)
    for start in range(0, 300, 5):
        response = procedure.receive(observations(values[start : start + 5], start=start + 1))
        evidence = calculate_checkpoint_evidence(values[: start + 5])
        assert procedure.snapshot().estimate == pytest.approx(evidence.mean_estimate)
        assert procedure.snapshot().interval == pytest.approx(
            (evidence.ci_lower, evidence.ci_upper)
        )
        assert isinstance(response, AcquisitionRequest)
        if start < 295:
            assert not evaluate_naive_fwci_checkpoint(legacy, evidence).should_stop
    assert evaluate_naive_fwci_checkpoint(legacy, evidence).stop_reason == "n_max_reached"
    assert procedure.snapshot().stop_reason is None
    assert response == AcquisitionRequest(5, "precision")


def test_precision_condition_preserves_inclusive_threshold():
    evidence = calculate_checkpoint_evidence([99.0, 101.0, 100.0, 100.0, 100.0])
    epsilon = evidence.relative_half_width
    assert fwci_precision_is_reached(evidence, n_min=5, relative_epsilon=epsilon)
    assert not fwci_precision_is_reached(evidence, n_min=6, relative_epsilon=epsilon)
    assert not fwci_precision_is_reached(evidence, n_min=5, relative_epsilon=epsilon / 2)


def test_instances_and_rejected_acquisitions_do_not_contaminate_state():
    config = NaiveFWCIConfig(n_min=10, batch_size=5)
    first, second = NaiveFWCIProcedure(config), NaiveFWCIProcedure(config)
    with pytest.raises(ValueError, match="started"):
        first.receive(observations([100.0] * 5))
    first.start()
    second.start()
    with pytest.raises(ValueError, match="already started"):
        first.start()
    first.receive(observations([100.0] * 5))
    before = first.snapshot()
    with pytest.raises(ValueError, match="complete"):
        first.receive(observations([100.0], start=6))
    with pytest.raises(ValueError, match="ordered"):
        first.receive(observations([100.0] * 5))
    with pytest.raises(ValueError, match="campaign"):
        first.receive(observations([100.0] * 5, start=6, campaign_id=2))
    assert first.snapshot() == before
    assert second.snapshot().sample_count == 0
    assert isinstance(first.receive(observations([100.0] * 5, start=6)), ProcedureOutcome)
    assert isinstance(second.receive(observations([100.0] * 5)), AcquisitionRequest)


def test_zero_mean_does_not_invent_relative_precision():
    procedure = NaiveFWCIProcedure(NaiveFWCIConfig(n_min=2, batch_size=2))
    procedure.start()
    assert isinstance(procedure.receive(observations([-1.0, 1.0])), AcquisitionRequest)
    assert procedure.snapshot().estimate == 0.0
    assert procedure.snapshot().interval is not None


@pytest.mark.parametrize(
    "kwargs",
    [
        {"n_min": 0},
        {"batch_size": True},
        {"relative_epsilon": float("nan")},
        {"relative_epsilon": -1.0},
        {"confidence_level": 1.0},
    ],
)
def test_invalid_procedure_config_is_rejected(kwargs):
    values = dict(n_min=50, batch_size=5)
    values.update(kwargs)
    with pytest.raises(ValueError):
        NaiveFWCIConfig(**values)
