from itertools import count

import numpy as np
import pytest

from sandbox_aero.experiments.procedure_execution import Observation, SampleInput
from sandbox_aero.stopping.asapy_basic_stop_procedure import (
    AsapyBasicStopConfig,
    AsapyBasicStopProcedure,
)
from sandbox_aero.stopping.criteria import asapy_basic_stop_is_reached, asapy_stability_is_reached
from sandbox_aero.stopping.procedures import AcquisitionRequest
from sandbox_aero.stopping.statistics import calculate_checkpoint_evidence

THRESHOLD = 0.02


def run_until_stop(procedure, values):
    ids = count(1)
    request = procedure.start()
    while isinstance(request, AcquisitionRequest):
        batch = [
            Observation(SampleInput(1, 1, next(ids), 1, None), value, None)
            for value in (next(values) for _ in range(procedure.config.batch_size))
        ]
        request = procedure.receive(batch)
    return request


def test_stops_at_the_first_batch_where_both_changes_are_below_the_threshold():
    values = [10.0, 12.0] * 50
    expected = next(
        n
        for n in range(4, 101, 2)
        if abs(np.mean(values[:n]) / np.mean(values[: n - 2]) - 1) < THRESHOLD
        and abs(np.std(values[:n], ddof=1) / np.std(values[: n - 2], ddof=1) - 1) < THRESHOLD
    )
    outcome = run_until_stop(
        AsapyBasicStopProcedure(AsapyBasicStopConfig(2, THRESHOLD)), iter(values)
    )
    assert outcome.sample_count == expected < 50  # the port would wait for n_min = 50


def test_a_change_exactly_at_the_threshold_stops_the_port_but_not_the_real_rule():
    evidence = calculate_checkpoint_evidence(
        [10.0, 12.0],
        previous_mean_estimate=11.0 / (1 + THRESHOLD),
        previous_standard_deviation=np.std([10.0, 12.0], ddof=1) / (1 + THRESHOLD),
    )
    # Set the exact tie on the evidence: floating-point ratios rarely land on it.
    tied = type(evidence)(
        **{
            **evidence.__dict__,
            "relative_change": THRESHOLD,
            "relative_standard_deviation_change": THRESHOLD,
        }
    )
    assert asapy_stability_is_reached(tied, n_min=2, threshold=THRESHOLD)
    assert not asapy_basic_stop_is_reached(tied, threshold=THRESHOLD)


def test_the_first_batch_never_stops_because_no_previous_state_exists():
    procedure = AsapyBasicStopProcedure(AsapyBasicStopConfig(2, 0.5))
    procedure.start()
    batch = [Observation(SampleInput(1, 1, i, 1, None), 10.0, None) for i in (1, 2)]
    assert isinstance(procedure.receive(batch), AcquisitionRequest)


def test_rejects_the_config_of_another_procedure():
    with pytest.raises(ValueError, match="AsapyBasicStopConfig"):
        AsapyBasicStopProcedure(object())
