"""Resumable study run: one directory per run, one per campaign, never overwritten.

Layout: ``<run>/<condition>/campaigns/<id>/`` holds ``plan.json``, one result directory
per method (``write_campaign_result``, the pilot v2 format) and ``record.json``, written
last as the completion marker. A resume skips completed campaigns and renames a
partial campaign to ``<id>.interrupted-<k>``; deterministic streams redo it exactly.
A technical failure (U17) keeps its evidence and stops the run without retry.
"""

import json
import logging
import resource
from dataclasses import asdict
from itertools import count as counter
from pathlib import Path
from time import perf_counter
from typing import Any

from sandbox_aero.reporting.campaign_results import (
    COST_STATUS_BY_MODE,
    EVALUATION_MODE_OPERATIONAL_STOP,
    CampaignProvenance,
    write_campaign_result,
)
from sandbox_aero.study.campaign_events import MethodRecord
from sandbox_aero.study.config import ConditionSpec, StudyConfig, load_study_config
from sandbox_aero.study.paired_campaign import (
    PairedCampaign,
    PreparedMethod,
    method_record,
    prepare_methods,
    run_paired_campaign,
)
from sandbox_aero.study.run_outputs import (
    code_provenance,
    replace_json,
    sha256_file,
    utc_now,
    working_tree_patch,
    write_new_json,
)
from sandbox_aero.study.streams import assert_distinct_streams

logger = logging.getLogger(__name__)
CONFIG_SNAPSHOT = "config-snapshot.json"
MANIFEST = "manifest.json"
RECORD = "record.json"
PROCEDURE_VERSION = "online-v1"
PROGRESS_EVERY = 25


class StudyTechnicalFailure(RuntimeError):
    """A T failure stopped the run; its evidence stays on disk."""


def start_study_run(
    *,
    config_path: Path,
    output_dir: Path,
    conditions: tuple[str, ...] | None,
    methods: tuple[str, ...] | None,
    command: str,
) -> dict[str, Any]:
    config = load_study_config(config_path).select(conditions=conditions, methods=methods)
    manifest = _initial_manifest(config, config_sha256=sha256_file(config_path))
    output_dir.mkdir(parents=True, exist_ok=False)
    (output_dir / CONFIG_SNAPSHOT).write_bytes(config_path.read_bytes())
    (output_dir / "working-tree.patch").write_bytes(working_tree_patch())
    write_new_json(output_dir / MANIFEST, manifest)
    return _execute(config, output_dir, manifest, command)


def resume_study_run(*, output_dir: Path, command: str) -> dict[str, Any]:
    """Continue with the snapshot config and selection; refuse changed package sources."""
    manifest = json.loads((output_dir / MANIFEST).read_text())
    if manifest["status"] == "completed":
        raise ValueError("run already completed")
    if code_provenance()["source_sha256"] != manifest["code"]["source_sha256"]:
        raise ValueError("package sources changed since the run started; refuse to mix code")
    selection = manifest["selection"]
    config = load_study_config(output_dir / CONFIG_SNAPSHOT).select(
        conditions=tuple(selection["conditions"]), methods=tuple(selection["methods"])
    )
    return _execute(config, output_dir, manifest, command)


def load_condition_records(
    run_dir: Path, condition: str, campaign_count: int
) -> list[MethodRecord]:
    """Records of campaigns ``1..campaign_count``; all must be complete."""
    records = []
    for campaign_id in range(1, campaign_count + 1):
        path = run_dir / condition / "campaigns" / f"{campaign_id:04d}" / RECORD
        if not path.exists():
            raise ValueError(f"campaign {campaign_id} of {condition} is not complete")
        for item in json.loads(path.read_text())["methods"]:
            interval = item["interval"]
            records.append(
                MethodRecord(
                    campaign_id,
                    item["method"],
                    item["status"],
                    item["cost"],
                    item["estimate"],
                    None if interval is None else tuple(interval),
                    item["stop_reason"],
                )
            )
    return records


def _execute(
    config: StudyConfig, output_dir: Path, manifest: dict[str, Any], command: str
) -> dict[str, Any]:
    attempt = {"started_at": utc_now(), "command": command, "status": "running"}
    manifest["status"] = "running"
    manifest["attempts"].append(attempt)
    replace_json(output_dir / MANIFEST, manifest)
    try:
        for condition in config.conditions:
            _run_condition(config, condition, output_dir, manifest)
    except Exception as error:
        manifest["status"] = attempt["status"] = "failed"
        manifest["error"] = f"{type(error).__name__}: {error}"
        attempt["finished_at"] = utc_now()
        replace_json(output_dir / MANIFEST, manifest)
        raise
    manifest["status"] = attempt["status"] = "completed"
    attempt["finished_at"] = utc_now()
    attempt["peak_rss_kib"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    manifest["error"] = None
    replace_json(output_dir / MANIFEST, manifest)
    return manifest


def _run_condition(
    config: StudyConfig, condition: ConditionSpec, output_dir: Path, manifest: dict[str, Any]
) -> None:
    methods = prepare_methods(config, condition)
    state = manifest["conditions"][condition.name]
    campaigns_dir = output_dir / condition.name / "campaigns"
    campaigns_dir.mkdir(parents=True, exist_ok=True)
    revision = manifest["code"]["revision"] or "unknown"
    code_label = revision + ("-dirty" if manifest["code"]["status_porcelain"] else "")
    start = perf_counter()
    for campaign_id in range(1, config.campaign_count + 1):
        directory = campaigns_dir / f"{campaign_id:04d}"
        if (directory / RECORD).exists():
            continue
        if directory.exists():
            directory.rename(_free_name(directory))
        paired = run_paired_campaign(
            config=config, condition=condition, methods=methods, campaign_id=campaign_id
        )
        record = _write_campaign(paired, directory, methods, condition, code_label, config)
        state["completed_campaigns"] += 1
        state["scenario_calls"] += sum(item["cost"] for item in record["methods"])
        state["elapsed_seconds"] += perf_counter() - start
        start = perf_counter()
        replace_json(output_dir / MANIFEST, manifest)
        if paired.technical_failures:
            raise StudyTechnicalFailure(
                f"{condition.name} campaign {campaign_id}: {paired.technical_failures}"
            )
        if campaign_id % PROGRESS_EVERY == 0:
            logger.info("%s: %d/%d campaigns", condition.name, campaign_id, config.campaign_count)
    records_path = output_dir / condition.name / "records.jsonl"
    if not records_path.exists():
        calls = 0
        with records_path.open("x", encoding="utf-8") as stream:
            for campaign_id in range(1, config.campaign_count + 1):
                record = json.loads((campaigns_dir / f"{campaign_id:04d}" / RECORD).read_text())
                calls += sum(item["cost"] for item in record["methods"])
                stream.write(json.dumps(record, sort_keys=True) + "\n")
        # Recount from the records: a crash between record and manifest write loses no count.
        state["completed_campaigns"], state["scenario_calls"] = config.campaign_count, calls
        state["records_sha256"] = sha256_file(records_path)
        replace_json(output_dir / MANIFEST, manifest)


def _write_campaign(
    paired: PairedCampaign,
    directory: Path,
    methods: tuple[PreparedMethod, ...],
    condition: ConditionSpec,
    code_label: str,
    config: StudyConfig,
) -> dict[str, Any]:
    directory.mkdir(parents=True)
    plan = directory / "plan.json"
    write_new_json(plan, [asdict(sample) for sample in paired.samples])
    plan_sha256 = sha256_file(plan)
    items = []
    for prepared, result in zip(methods, paired.results, strict=True):
        target = directory / prepared.spec.name
        write_campaign_result(
            result,
            target,
            provenance=CampaignProvenance(
                f"{condition.name}/campaigns/{directory.name}/plan.json",
                plan_sha256,
                code_label,
                result.config.scenario_id,
                PROCEDURE_VERSION,
                asdict(prepared.settings),
                EVALUATION_MODE_OPERATIONAL_STOP,
            ),
        )
        items.append(
            {
                **asdict(method_record(result)),
                "attempted": result.attempted,
                "failed_attempts": result.failed_attempts,
                "sample_count": None if result.outcome is None else result.outcome.sample_count,
                "error": result.error,
                "result_manifest_sha256": sha256_file(target / "manifest.json"),
            }
        )
    record = {
        "campaign_id": paired.campaign_id,
        "condition": condition.name,
        "stream_keys": {
            name: list(paired.streams.key(c)) for name, c in config.scenario.components.items()
        },
        "plan_sha256": plan_sha256,
        "methods": items,
    }
    replace_json(directory / RECORD, record)
    return record


def _initial_manifest(config: StudyConfig, *, config_sha256: str) -> dict[str, Any]:
    plan = config.reference_plan
    components = config.scenario.components
    keys = [
        (purpose, condition.index, campaign_id, component)
        for purpose in (config.campaign_purpose,)
        for condition in config.conditions
        for campaign_id in range(1, config.campaign_count + 1)
        for component in components.values()
    ] + [
        (purpose, condition.index, component)
        for purpose in (plan.preliminary_purpose, plan.final_purpose)
        for condition in config.conditions
        for component in components.values()
    ]
    checked = assert_distinct_streams(config.master_seed, keys)
    conditions = {}
    for condition in config.conditions:
        methods = prepare_methods(config, condition)
        conditions[condition.name] = {
            "index": condition.index,
            "n_max": condition.n_max,
            "model": dict(condition.settings),
            "reference": asdict(condition.reference),
            "half_width_target": config.rules.relative_precision * condition.reference.value,
            "method_settings": {m.spec.name: asdict(m.settings) for m in methods},
            "completed_campaigns": 0,
            "scenario_calls": 0,
            "elapsed_seconds": 0.0,
        }
    return {
        "status": "created",
        "created_at": utc_now(),
        "protocol_version": config.protocol_version,
        "config_sha256": config_sha256,
        "selection": {
            "conditions": [c.name for c in config.conditions],
            "methods": [m.name for m in config.methods],
        },
        "scenario": repr(config.scenario),
        "campaign_count": config.campaign_count,
        "master_seed": config.master_seed,
        "spawn_key": "(purpose, condition, campaign, component)",
        "campaign_purpose": config.campaign_purpose,
        "components": components,
        "stream_check": {"keys_checked": checked, "distinct_initial_states": True},
        "evaluation_mode": EVALUATION_MODE_OPERATIONAL_STOP,
        "cost_status": COST_STATUS_BY_MODE[EVALUATION_MODE_OPERATIONAL_STOP],
        "cost_unit": "scenario_calls",
        "automatic_retries": 0,
        "conditions": conditions,
        "methods": [asdict(m) for m in config.methods],
        "excluded_methods": [asdict(m) for m in config.excluded_methods],
        "code": code_provenance(),
        "attempts": [],
        "error": None,
    }


def _free_name(directory: Path) -> Path:
    for index in counter(1):
        candidate = directory.with_name(f"{directory.name}.interrupted-{index}")
        if not candidate.exists():
            return candidate
    raise AssertionError("unreachable")


def load_run_config(run_dir: Path) -> tuple[StudyConfig, dict[str, Any]]:
    """Snapshot config restricted to the run's selection, plus the run manifest."""
    manifest = json.loads((run_dir / MANIFEST).read_text())
    selection = manifest["selection"]
    config = load_study_config(run_dir / CONFIG_SNAPSHOT).select(
        conditions=tuple(selection["conditions"]), methods=tuple(selection["methods"])
    )
    return config, manifest
