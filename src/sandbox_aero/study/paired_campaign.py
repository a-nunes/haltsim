"""One study campaign: every method on the same samples, operational stop (A3 U04-U19).

Costs are realized scenario calls counted by the unchanged runner. Terminal semantics
(U19) are the runner's: the full terminal check precedes the cap, so a rule met
exactly at ``n_max`` completes; a request without budget gives ``n_max_reached`` and an
indivisible request that does not fit gives ``budget_insufficient``.
"""

from dataclasses import dataclass
from functools import partial
from typing import Any

from sandbox_aero.experiments.campaign_runner import CampaignConfig, CampaignResult
from sandbox_aero.experiments.procedure_comparison import ProcedureSpec, compare_procedures
from sandbox_aero.experiments.procedure_execution import SampleInput
from sandbox_aero.sampling.campaign_source import CampaignSource
from sandbox_aero.study.campaign_events import STATISTICAL_STATUSES, MethodRecord
from sandbox_aero.study.conditioned_route import build_samples, execute_conditioned_sample
from sandbox_aero.study.config import (
    ConditionSpec,
    MethodSpec,
    StudyConfig,
    create_procedure,
    procedure_settings,
)
from sandbox_aero.study.streams import SeedStreams

PAIRED_PROCEDURE_ID = "paired"


@dataclass(frozen=True)
class PreparedMethod:
    spec: MethodSpec
    settings: Any


@dataclass(frozen=True)
class PairedCampaign:
    campaign_id: int
    streams: SeedStreams
    samples: tuple[SampleInput, ...]
    results: tuple[CampaignResult, ...]

    @property
    def technical_failures(self) -> tuple[str, ...]:
        """``source_exhausted`` and ``failed`` are T investigations, not statistics (U17)."""
        return tuple(
            r.config.procedure_id for r in self.results if r.status not in STATISTICAL_STATUSES
        )


def prepare_methods(config: StudyConfig, condition: ConditionSpec) -> tuple[PreparedMethod, ...]:
    """Fix ``d = relative_precision * r`` of the condition before any execution."""
    if condition.reference is None:
        raise ValueError(f"condition {condition.name} has no reference r yet")
    target = config.rules.relative_precision * condition.reference.value
    return tuple(
        PreparedMethod(m, procedure_settings(m, n_max=condition.n_max, half_width_target=target))
        for m in config.methods
    )


def campaign_streams(config: StudyConfig, condition: ConditionSpec, campaign_id: int):
    return SeedStreams(config.master_seed, (config.campaign_purpose, condition.index, campaign_id))


def run_paired_campaign(
    *,
    config: StudyConfig,
    condition: ConditionSpec,
    methods: tuple[PreparedMethod, ...],
    campaign_id: int,
) -> PairedCampaign:
    """Fresh source and procedure per method; samples are shared, so draws are paired."""
    streams = campaign_streams(config, condition, campaign_id)
    samples = build_samples(
        scenario=config.scenario,
        condition=condition.model,
        streams=streams,
        count=condition.n_max,
        campaign_id=campaign_id,
        campaign_seed=config.master_seed,
    )
    results = compare_procedures(
        CampaignConfig(
            campaign_id,
            config.master_seed,
            config.scenario.label,
            PAIRED_PROCEDURE_ID,
            condition.n_max,
        ),
        source_factory=lambda: CampaignSource(samples),
        executor=execute_conditioned_sample,
        procedures=[
            ProcedureSpec(m.spec.name, partial(create_procedure, m.spec, m.settings))
            for m in methods
        ],
    )
    _check_pairing(results)
    return PairedCampaign(campaign_id, streams, samples, results)


def method_record(result: CampaignResult) -> MethodRecord:
    outcome = result.outcome
    return MethodRecord(
        campaign_id=result.config.campaign_id,
        method=result.config.procedure_id,
        status=result.status,
        cost=result.cost,
        estimate=None if outcome is None else outcome.estimate,
        interval=None if outcome is None else outcome.interval,
        stop_reason=None if outcome is None else outcome.stop_reason,
    )


def _check_pairing(results: tuple[CampaignResult, ...]) -> None:
    seen: dict[int, float] = {}
    for result in results:
        for observation in result.observations:
            sample_id = observation.sample.sample_id
            if seen.setdefault(sample_id, observation.response) != observation.response:
                raise RuntimeError(f"pairing violated at sample {sample_id}")
