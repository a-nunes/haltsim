"""Replay of closed ASA rounds: the ASA ran ``n_max`` per campaign; the criteria run afterwards.

Each campaign reuses the study samples, so a change in the DOE stops the replay. A row
without a value in the response column (``no_shot``, ``no_detonation``, ``no_detection``)
stays out of the sequence and still counts in the cost (decision of 2026-10-30, items 11
and 13). The time to kill exists in those rows, so it keeps them.
"""

import json
from dataclasses import replace
from functools import partial
from math import isnan
from pathlib import Path
from typing import Any

import pandas as pd

from sandbox_aero.experiments.campaign_runner import CampaignConfig, CampaignResult
from sandbox_aero.experiments.procedure_comparison import ProcedureSpec, compare_procedures
from sandbox_aero.experiments.procedure_execution import Observation
from sandbox_aero.reporting.campaign_results import COST_STATUS_BY_MODE, EVALUATION_MODE_REPLAY
from sandbox_aero.sampling.recorded_trajectory import RecordedTrajectory
from sandbox_aero.study.campaign_events import STATISTICAL_STATUSES, MethodRecord
from sandbox_aero.study.config import ConditionSpec, ReferenceValue, StudyConfig, create_procedure
from sandbox_aero.study.evaluation import evaluate_study, write_evaluation
from sandbox_aero.study.paired_campaign import (
    PAIRED_PROCEDURE_ID,
    campaign_streams,
    method_record,
    prepare_methods,
)
from sandbox_aero.study.reference import summarize_reference
from sandbox_aero.study.run_outputs import sha256_file

ROUND_FAILED_STATUS = "failed"
ASA_RESPONSE_COLUMNS = {
    "fuel_consumed": "fuel_consumed",
    "first_miss_m": "miss_first_m",
    "time_to_kill_s": "target_tof_s",
    "detection_range_nm": "detection_range_nm",
}


def load_round_results(path: Path) -> pd.DataFrame:
    """Read ``results.csv.gz`` of the round executor; an open round cannot be evaluated."""
    frame = pd.read_csv(path, float_precision="round_trip")
    open_rows = frame["status"].isna() | (frame["status"] == ROUND_FAILED_STATUS)
    if open_rows.any():
        raise ValueError(f"{path}: {int(open_rows.sum())} rows have no result; round not closed")
    return frame.sort_values("experiment", ignore_index=True)


def summarize_round_reference(
    *, config: StudyConfig, results: list[pd.DataFrame]
) -> dict[str, Any]:
    """Same formulas as the HaltSim reference; ``results`` are the final stage and extensions."""
    frame = pd.concat(results, ignore_index=True)
    if frame["experiment"].duplicated().any():
        raise ValueError("reference rounds repeat an experiment")
    plan = config.reference_plan
    values = frame[ASA_RESPONSE_COLUMNS[config.scenario.response]].dropna()
    summary = summarize_reference(
        values.tolist(),
        confidence_level=plan.confidence_level,
        relative_target=plan.relative_half_width_target,
    )
    return {
        **summary,
        "executions": len(frame),
        "statuses": frame["status"].value_counts().to_dict(),
    }


def replay_round(
    *, config: StudyConfig, condition: ConditionSpec, results: pd.DataFrame
) -> list[MethodRecord]:
    records: list[MethodRecord] = []
    for campaign_id, rows in results.groupby("unit", sort=True):
        records.extend(_replay_campaign(config, condition, int(campaign_id), rows))
    return records


def run_round_replay(
    *,
    config: StudyConfig,
    condition_name: str,
    results_path: Path,
    reference_path: Path,
    output_dir: Path,
    command: str,
) -> dict[str, Any]:
    """Evaluate one round with the ``r`` of the ASA, never with the ``r`` of the HaltSim."""
    reference = json.loads(reference_path.read_text(encoding="utf-8"))
    condition = replace(
        config.condition(condition_name),
        reference=ReferenceValue(
            reference["mean"], str(reference_path), sha256_file(reference_path)
        ),
    )
    selected = replace(config, conditions=(condition,))
    results = load_round_results(results_path)
    if results["unit"].nunique() != config.campaign_count:
        raise ValueError(f"{results_path}: the round must have {config.campaign_count} campaigns")
    records = replay_round(config=selected, condition=condition, results=results)
    evaluation = evaluate_study(selected, {condition.name: records})
    cost_status = COST_STATUS_BY_MODE[EVALUATION_MODE_REPLAY]
    evaluation["evaluation_mode"] = EVALUATION_MODE_REPLAY
    evaluation["round"] = {
        "rows": len(results),
        "statuses": results["status"].value_counts().to_dict(),
    }
    for method in evaluation["conditions"][0]["methods"]:
        method["cost"]["cost_status"] = method["a5"]["cost_status"] = cost_status
    write_evaluation(
        evaluation,
        output_dir,
        inputs={
            "results": str(results_path),
            "results_sha256": sha256_file(results_path),
            "reference_summary": str(reference_path),
            "reference_summary_sha256": sha256_file(reference_path),
            "command": command,
        },
    )
    _write_records(records, output_dir / "records.jsonl")
    return evaluation


def _write_records(records: list[MethodRecord], path: Path) -> None:
    """One line per campaign, like the HaltSim run: the VAMP1RE tool reads both the same way."""
    by_campaign: dict[int, list[dict[str, Any]]] = {}
    for record in records:
        by_campaign.setdefault(record.campaign_id, []).append(
            {
                "method": record.method,
                "status": record.status,
                "cost": record.cost,
                "estimate": record.estimate,
                "interval": None if record.interval is None else list(record.interval),
                "stop_reason": record.stop_reason,
            }
        )
    with path.open("x", encoding="utf-8") as stream:
        for campaign_id in sorted(by_campaign):
            line = {"campaign_id": campaign_id, "methods": by_campaign[campaign_id]}
            stream.write(json.dumps(line, sort_keys=True) + "\n")


def _replay_campaign(
    config: StudyConfig, condition: ConditionSpec, campaign_id: int, rows: pd.DataFrame
) -> list[MethodRecord]:
    if len(rows) != condition.n_max:
        raise ValueError(f"campaign {campaign_id} has {len(rows)} rows, not {condition.n_max}")
    scenario = config.scenario
    samples = scenario.build_samples(
        condition=condition.model,
        streams=campaign_streams(config, condition, campaign_id),
        count=condition.n_max,
        campaign_id=campaign_id,
        campaign_seed=config.master_seed,
    )
    column = ASA_RESPONSE_COLUMNS[scenario.response]
    observations = []
    for sample, row in zip(samples, rows.to_dict("records"), strict=True):
        for name, value in scenario.doe_columns(sample.payload).items():
            if row[name] != value:
                raise ValueError(f"campaign {campaign_id}: {name} differs from the study samples")
        if not isnan(row[column]):
            observations.append(Observation(sample, float(row[column]), {}))
    trajectory = RecordedTrajectory(tuple(observations))
    usable = len(observations)
    methods = prepare_methods(config, replace(condition, n_max=usable))
    results = compare_procedures(
        CampaignConfig(
            campaign_id, config.master_seed, scenario.label, PAIRED_PROCEDURE_ID, usable
        ),
        source_factory=trajectory.source,
        executor=trajectory.execute,
        procedures=[
            ProcedureSpec(m.spec.name, partial(create_procedure, m.spec, m.settings))
            for m in methods
        ],
    )
    for result in results:
        if result.status not in STATISTICAL_STATUSES:
            raise RuntimeError(f"campaign {campaign_id}: {result.config.procedure_id} failed")
    return [replace(method_record(r), cost=_executions_used(r)) for r in results]


def _executions_used(result: CampaignResult) -> int:
    """``sample_id`` is the position in the DOE, so skipped rows before the last one count.

    shortcut: a skipped row after the last usable one does not count; refine it if a
    rare case stops being rare.
    """
    return result.observations[-1].sample.sample_id if result.observations else 0
