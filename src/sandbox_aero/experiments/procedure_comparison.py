"""Compose isolated online runs; compare received outcomes without rerunning rules."""

from collections.abc import Callable, Sequence
from dataclasses import dataclass, replace

from sandbox_aero.experiments.campaign_runner import CampaignConfig, CampaignResult, run_campaign
from sandbox_aero.experiments.procedure_execution import SampleSource, ScenarioExecutor
from sandbox_aero.stopping.procedures import Procedure


@dataclass(frozen=True)
class ProcedureSpec:
    procedure_id: str
    create: Callable[[], Procedure]


def compare_procedures[T, D](
    config: CampaignConfig,
    *,
    source_factory: Callable[[], SampleSource[T]],
    executor: ScenarioExecutor[T, D],
    procedures: Sequence[ProcedureSpec],
) -> tuple[CampaignResult[T, D], ...]:
    """Use fresh sources and procedure instances; no shared simulation cache."""
    ids = [spec.procedure_id for spec in procedures]
    if not ids or len(set(ids)) != len(ids):
        raise ValueError("provide nonempty unique procedure IDs")
    results = []
    sources, instances = [], []
    for spec in procedures:
        source, procedure = source_factory(), spec.create()
        if any(source is old for old in sources) or any(procedure is old for old in instances):
            raise ValueError("factories must return fresh source and procedure instances")
        sources.append(source)
        instances.append(procedure)
        results.append(
            run_campaign(
                replace(config, procedure_id=spec.procedure_id),
                source=source,
                executor=executor,
                procedure=procedure,
            )
        )
    return tuple(results)


def summarize_procedure_comparison(
    results: Sequence[CampaignResult],
) -> tuple[dict[str, object], ...]:
    """Native estimates/intervals remain absent when not supplied; no ranking."""
    return tuple(
        {
            "campaign_id": r.config.campaign_id,
            "procedure_id": r.config.procedure_id,
            "status": r.status,
            "cost": r.cost,
            "attempted": r.attempted,
            "stop_reason": r.outcome.stop_reason if r.outcome else None,
            "estimate": r.outcome.estimate if r.outcome else None,
            "interval": r.outcome.interval if r.outcome else None,
        }
        for r in results
    )
