import pytest

from sandbox_aero.experiments.campaign_runner import CampaignConfig
from sandbox_aero.experiments.procedure_comparison import (
    ProcedureSpec,
    compare_procedures,
    summarize_procedure_comparison,
)
from sandbox_aero.experiments.procedure_execution import Observation, SampleInput
from sandbox_aero.sampling.campaign_source import CampaignSource
from sandbox_aero.stopping.fixed_budget_procedure import FixedBudgetConfig, FixedBudgetProcedure
from sandbox_aero.stopping.naive_fwci_procedure import NaiveFWCIConfig, NaiveFWCIProcedure


def test_comparison_uses_same_prefix_but_separate_calls_and_native_outputs():
    samples = tuple(SampleInput(1, 2026, i, i, 100.0) for i in range(1, 11))
    calls = []

    def executor(sample):
        calls.append(sample.sample_id)
        return Observation(sample, sample.payload, None)

    results = compare_procedures(
        CampaignConfig(1, 2026, "scalar", "comparison", 10),
        source_factory=lambda: CampaignSource(samples),
        executor=executor,
        procedures=(
            ProcedureSpec("naive", lambda: NaiveFWCIProcedure(NaiveFWCIConfig(5, 5))),
            ProcedureSpec("fixed", lambda: FixedBudgetProcedure(FixedBudgetConfig(10))),
        ),
    )
    assert [r.cost for r in results] == [5, 10]
    assert calls == list(range(1, 6)) + list(range(1, 11))
    assert results[0].observations == results[1].observations[:5]
    summary = summarize_procedure_comparison(results)
    assert summary[0]["interval"] == (100.0, 100.0)
    assert summary[1]["interval"] is None


def test_two_stage_extension_example_is_a_runnable_regression():
    import runpy

    runpy.run_path("examples/online_extension.py", run_name="__main__")


def test_comparison_refuses_reused_mutable_instances():
    shared = FixedBudgetProcedure(FixedBudgetConfig(1))
    with pytest.raises(ValueError, match="fresh"):
        compare_procedures(
            CampaignConfig(1, 0, "scalar", "comparison", 1),
            source_factory=lambda: CampaignSource([SampleInput(1, 0, 1, 0, 1)]),
            executor=lambda s: Observation(s, 1, None),
            procedures=(ProcedureSpec("a", lambda: shared), ProcedureSpec("b", lambda: shared)),
        )
