"""Reference ``r`` per condition (A3 U01, v1.0 §10): preliminary, fixed final size, extension.

Same rule as the nominal reference of 2026-10-08: an independent MC preliminary
sizes the final reference for a relative half-width target at a normal-approximation
confidence level; the final reference uses new streams. While the target is missed,
an extension continues the final streams up to the size planned from the cumulative
sample (author decision, 2026-10-20). Summary keys and formulas follow the 2026-10-08
scripts exactly.
"""

import json
import logging
import resource
from collections.abc import Mapping, Sequence
from math import ceil, sqrt
from pathlib import Path
from statistics import NormalDist
from time import perf_counter
from typing import Any

import numpy as np

from sandbox_aero.study.conditions import Condition
from sandbox_aero.study.config import ConditionSpec, StudyConfig
from sandbox_aero.study.run_outputs import (
    artifact_hashes,
    code_provenance,
    replace_json,
    sha256_file,
    utc_now,
    write_new_csv,
    write_new_json,
)
from sandbox_aero.study.scenario_port import ScenarioPort
from sandbox_aero.study.streams import SeedStreams, assert_distinct_streams

logger = logging.getLogger(__name__)
INTERVAL_CAVEAT = "Normal approximation; no guaranteed finite-sample coverage"
EXTENSION_CAVEAT = "Adaptive extension: normal approximation, no guaranteed 99% coverage"


def simulate_reference_rows(
    *,
    scenario: ScenarioPort,
    condition: Condition | None,
    streams: SeedStreams,
    first_sample_id: int,
    last_sample_id: int,
) -> list[dict[str, Any]]:
    """Scenario calls for ``first..last``; draws always start at sample 1 (continuation)."""
    if not 1 <= first_sample_id <= last_sample_id:
        raise ValueError("require 1 <= first_sample_id <= last_sample_id")
    samples = scenario.build_samples(
        condition=condition,
        streams=streams,
        count=last_sample_id,
        campaign_id=1,
        campaign_seed=streams.master_seed,
    )
    return [
        {"sample_id": sample.sample_id, **scenario.reference_row(sample, scenario.execute(sample))}
        for sample in samples[first_sample_id - 1 :]
    ]


def summarize_reference(
    responses: Sequence[float], *, confidence_level: float, relative_target: float
) -> dict[str, Any]:
    values = np.asarray(responses, dtype=float)
    if values.size < 2 or not np.isfinite(values).all() or not (values > 0).all():
        raise ValueError("reference responses must be at least two finite positive values")
    mean = float(values.mean())
    standard_deviation = float(values.std(ddof=1))
    standard_error = standard_deviation / sqrt(values.size)
    critical = NormalDist().inv_cdf((1 + confidence_level) / 2)
    half_width = critical * standard_error
    return {
        "sample_count": int(values.size),
        "mean": mean,
        "standard_deviation": standard_deviation,
        "standard_error": standard_error,
        "normal_approximation_confidence_level": confidence_level,
        "critical_value": critical,
        "half_width": half_width,
        "relative_half_width": half_width / abs(mean),
        "interval_lower": mean - half_width,
        "interval_upper": mean + half_width,
        "target_relative_half_width": relative_target,
        "precision_target_met": bool(half_width / abs(mean) <= relative_target),
        "planning_absolute_half_width": relative_target * abs(mean),
        "planned_reference_size_approximation": ceil(
            (critical * standard_deviation / (relative_target * abs(mean))) ** 2
        ),
    }


def run_condition_reference(
    *, config: StudyConfig, condition: ConditionSpec, output_dir: Path, command: str
) -> dict[str, Any]:
    """Run preliminary, final and extensions into ``output_dir/<stage>``; return the last summary.

    Each extension strictly grows the sample: a missed target means the planned size
    ``ceil((z * s / (target * mean)) ** 2)`` exceeds the current size.
    """
    plan = config.reference_plan
    preliminary = SeedStreams(config.master_seed, (plan.preliminary_purpose, condition.index))
    final = SeedStreams(config.master_seed, (plan.final_purpose, condition.index))
    keys = [s.key(c) for s in (preliminary, final) for c in config.scenario.components.values()]
    assert_distinct_streams(config.master_seed, keys)
    output_dir.mkdir(parents=True, exist_ok=False)
    stage = _ReferenceStages(config, condition, output_dir, command)
    rows = stage.run("preliminary", preliminary, 1, plan.preliminary_sample_count)
    summary = stage.summarize("preliminary", rows, preliminary)
    final_size = summary["planned_reference_size_approximation"]
    final_rows = stage.run("final", final, 1, final_size)
    summary = stage.summarize("final", final_rows, final)
    extension = 0
    while not summary["precision_target_met"]:
        extension += 1
        name = f"extension-{extension:02d}"
        planned = summary["planned_reference_size_approximation"]
        extra = stage.run(name, final, len(final_rows) + 1, planned)
        final_rows = final_rows + extra
        summary = stage.summarize(name, final_rows, final, new_rows=extra)
    return summary


def set_config_references(config_path: Path, reference_dir: Path) -> dict[str, float]:
    """Copy ``r`` of each condition from its last stage; ``r`` is fixed before the campaigns."""
    raw = json.loads(config_path.read_text(encoding="utf-8"))
    values = {}
    for item in raw["conditions"]:
        stages = reference_dir / item["name"]
        extensions = sorted(stages.glob("extension-*"))
        path = (extensions[-1] if extensions else stages / "final") / "summary.json"
        summary = json.loads(path.read_text(encoding="utf-8"))
        if not summary["precision_target_met"]:
            raise ValueError(f"{path}: the reference misses its precision target")
        item["reference"] = {
            "value": summary["mean"],
            "source": str(path),
            "summary_sha256": sha256_file(path),
        }
        values[item["name"]] = summary["mean"]
    replace_json(config_path, raw)
    return values


class _ReferenceStages:
    def __init__(self, config: StudyConfig, condition: ConditionSpec, root: Path, command: str):
        self.config, self.condition, self.root, self.command = config, condition, root, command
        self.seconds: dict[str, float] = {}

    def run(self, name: str, streams: SeedStreams, first: int, last: int) -> list[dict]:
        logger.info("Reference %s/%s: samples %d..%d", self.condition.name, name, first, last)
        start = perf_counter()
        rows = simulate_reference_rows(
            scenario=self.config.scenario,
            condition=self.condition.reference_model,
            streams=streams,
            first_sample_id=first,
            last_sample_id=last,
        )
        self.seconds[name] = perf_counter() - start
        return rows

    def summarize(
        self,
        name: str,
        rows: list[dict],
        streams: SeedStreams,
        *,
        new_rows: list[dict] | None = None,
    ) -> dict[str, Any]:
        plan = self.config.reference_plan
        response = self.config.scenario.response
        written = rows if new_rows is None else new_rows
        _check_rows(written, first=written[0]["sample_id"], response=response)
        summary = summarize_reference(
            [row[response] for row in rows],
            confidence_level=plan.confidence_level,
            relative_target=plan.relative_half_width_target,
        )
        summary["interval_caveat"] = EXTENSION_CAVEAT if new_rows else INTERVAL_CAVEAT
        summary["simulation_seconds"] = self.seconds[name]
        directory = self.root / name
        directory.mkdir()
        observations = "additional_observations.csv" if new_rows else "observations.csv"
        write_new_csv(directory / observations, written)
        write_new_json(directory / "summary.json", summary)
        manifest = _stage_manifest(self, name=name, streams=streams, rows=written, summary=summary)
        manifest["artifacts"] = artifact_hashes(directory, [observations, "summary.json"])
        write_new_json(directory / "manifest.json", manifest)
        (directory / "verification-report.md").write_text(_report(name, manifest, summary))
        return summary


def _check_rows(rows: Sequence[Mapping[str, Any]], *, first: int, response: str) -> None:
    ids = [row["sample_id"] for row in rows]
    if ids != list(range(first, first + len(rows))):
        raise RuntimeError("reference sample IDs must be contiguous")
    if not all(row[response] > 0 for row in rows):
        raise RuntimeError("reference responses must be positive")


def _stage_manifest(
    stages: "_ReferenceStages",
    *,
    name: str,
    streams: SeedStreams,
    rows: Sequence[Mapping[str, Any]],
    summary: Mapping[str, Any],
) -> dict[str, Any]:
    condition, config = stages.condition, stages.config
    return {
        "status": "completed",
        "completed_at": utc_now(),
        "stage": name,
        "protocol_version": config.protocol_version,
        "condition": {
            "name": condition.name,
            "index": condition.index,
            "model": dict(condition.settings),
            "reference_model": repr(condition.reference_model),
        },
        "master_seed": config.master_seed,
        "stream_keys": {
            label: list(streams.key(c)) for label, c in config.scenario.components.items()
        },
        "stream_key_definition": "(purpose, condition, component)",
        "bit_generator": "PCG64",
        "sample_ids": [rows[0]["sample_id"], rows[-1]["sample_id"]],
        "scenario_calls": len(rows),
        "failures": 0,
        "scenario": repr(config.scenario),
        "reference_plan": repr(config.reference_plan),
        "simulation_seconds": summary["simulation_seconds"],
        "process_peak_rss_kib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        "code": code_provenance(),
        "command": stages.command,
    }


def _report(name: str, manifest: Mapping[str, Any], summary: Mapping[str, Any]) -> str:
    met = "atendida" if summary["precision_target_met"] else "NÃO atendida"
    return "\n".join(
        [
            f"# Verificação da referência: {manifest['condition']['name']}, etapa {name}",
            "",
            f"- Chamadas do cenário: {manifest['scenario_calls']}; falhas: 0.",
            f"- IDs: {manifest['sample_ids'][0]} a {manifest['sample_ids'][1]}, contíguos.",
            f"- Seed-mestra {manifest['master_seed']}; chaves: {manifest['stream_keys']}.",
            f"- Média {summary['mean']!r}; desvio amostral {summary['standard_deviation']!r}.",
            f"- Semi-largura relativa: {summary['relative_half_width']!r}; meta {met}.",
            f"- N planejado: {summary['planned_reference_size_approximation']}.",
            f"- Simulação: {summary['simulation_seconds']:.3f} s.",
            f"- Ressalva: {summary['interval_caveat']}.",
            f"- Comando: `{manifest['command']}`.",
            "",
        ]
    )
