import pytest

from sandbox_aero.experiments.campaign_runner import CampaignConfig, run_campaign
from sandbox_aero.experiments.procedure_execution import Observation, SampleInput
from sandbox_aero.sampling.campaign_plans import CampaignPlansConfig, write_campaign_plans
from sandbox_aero.sampling.campaign_source import CampaignSource, load_route_campaign_source
from sandbox_aero.sampling.plans import SamplingPlanConfig
from sandbox_aero.sampling.recorded_trajectory import RecordedTrajectory, record_trajectory
from sandbox_aero.scenarios.route_execution import execute_route_sample
from sandbox_aero.stopping.asapy_inspired_procedure import (
    AsapyInspiredConfig,
    AsapyInspiredProcedure,
)
from sandbox_aero.stopping.chow_robbins_procedure import ChowRobbinsConfig, ChowRobbinsProcedure
from sandbox_aero.stopping.confirmed_fwci_procedure import (
    ConfirmedFWCIConfig,
    ConfirmedFWCIProcedure,
)
from sandbox_aero.stopping.fixed_budget_procedure import FixedBudgetConfig, FixedBudgetProcedure
from sandbox_aero.stopping.grouped_contrast_procedure import (
    GroupedContrastConfig,
    GroupedContrastProcedure,
)
from sandbox_aero.stopping.grouped_variance_procedure import (
    GroupedVarianceConfig,
    GroupedVarianceProcedure,
)
from sandbox_aero.stopping.hu_double_sequential_procedure import (
    HuDoubleSequentialConfig,
    HuDoubleSequentialProcedure,
)
from sandbox_aero.stopping.hu_multistage_procedure import HuMultistageConfig, HuMultistageProcedure
from sandbox_aero.stopping.naive_fwci_procedure import NaiveFWCIConfig, NaiveFWCIProcedure
from sandbox_aero.stopping.relative_magnitude_procedure import (
    RelativeMagnitudeConfig,
    RelativeMagnitudeProcedure,
)
from sandbox_aero.stopping.steland_chang_procedure import StelandChangConfig, StelandChangProcedure
from sandbox_aero.stopping.sts_relative_procedure import STSRelativeConfig, STSRelativeProcedure

N_MAX = 300
D = 22.292233012455696  # pilot v2 absolute half-width, d = 0.02 * r
# Every procedure composed by the online CLI, with pilot v2 parameters.
PROCEDURES = {
    "naive_fwci": lambda: NaiveFWCIProcedure(NaiveFWCIConfig(50, 5)),
    "confirmed_fwci": lambda: ConfirmedFWCIProcedure(ConfirmedFWCIConfig(50, 5)),
    "asapy_relative_change": lambda: AsapyInspiredProcedure(AsapyInspiredConfig(50, 5)),
    "fixed_budget": lambda: FixedBudgetProcedure(FixedBudgetConfig(N_MAX)),
    "relative_magnitude": lambda: RelativeMagnitudeProcedure(RelativeMagnitudeConfig(50, 5)),
    "sts_relative": lambda: STSRelativeProcedure(STSRelativeConfig(0.02, 0.725)),
    "chow_robbins": lambda: ChowRobbinsProcedure(ChowRobbinsConfig(50, D)),
    "steland_chang": lambda: StelandChangProcedure(StelandChangConfig(50, D)),
    "hu_multistage": lambda: HuMultistageProcedure(HuMultistageConfig(51, 5, 0.5, D)),
    "hu_double_sequential": lambda: HuDoubleSequentialProcedure(
        HuDoubleSequentialConfig(51, 5, 0.5, D)
    ),
    "grouped_contrast": lambda: GroupedContrastProcedure(GroupedContrastConfig(10, 5, D)),
    "grouped_variance": lambda: GroupedVarianceProcedure(GroupedVarianceConfig(10, 5, D)),
}


@pytest.fixture(scope="module")
def plan_path(tmp_path_factory):
    directory = tmp_path_factory.mktemp("plans")
    return write_campaign_plans(
        CampaignPlansConfig(1, SamplingPlanConfig("mc", N_MAX, 2026)), directory / "plans"
    )[0]


@pytest.fixture(scope="module")
def trajectory(plan_path):
    return record_trajectory(
        load_route_campaign_source(plan_path), execute_route_sample, n_max=N_MAX
    )


@pytest.mark.parametrize("name", sorted(PROCEDURES))
def test_replay_matches_operational_stop_for_every_composed_procedure(name, plan_path, trajectory):
    config = CampaignConfig(1, 2026, "synthetic-route-model-v1", name, N_MAX)

    operational = run_campaign(
        config,
        source=load_route_campaign_source(plan_path),
        executor=execute_route_sample,
        procedure=PROCEDURES[name](),
    )
    replay = run_campaign(
        config,
        source=trajectory.source(),
        executor=trajectory.execute,
        procedure=PROCEDURES[name](),
    )

    assert replay.status == operational.status
    assert replay.cost == operational.cost
    assert replay.outcome == operational.outcome


def test_recording_executes_each_input_once_and_replay_never_executes():
    calls = []

    def executor(sample):
        calls.append(sample.sample_id)
        return Observation(sample, float(sample.sample_id), None)

    samples = [SampleInput(1, 2026, i, i, None) for i in range(1, 6)]
    recorded = record_trajectory(CampaignSource(samples), executor, n_max=3)
    replayed = [recorded.execute(sample) for sample in recorded.source().take(3)]

    assert calls == [1, 2, 3]
    assert [o.response for o in replayed] == [1.0, 2.0, 3.0]


def test_replay_rejects_inputs_outside_the_recording():
    recorded = RecordedTrajectory((Observation(SampleInput(1, 2026, 1, 1, None), 1.0, None),))

    with pytest.raises(ValueError, match="recorded trajectory"):
        recorded.execute(SampleInput(1, 2026, 2, 2, None))
