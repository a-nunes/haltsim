"""Evaluation per condition and method: adequacy requirements, diagnostics, preferences,
adequacy declaration (A5) and conditional selection (A3 U10-U13, U20).

Pure computation over method records; accepts any prefix of campaigns ``1..k``.
``n_max_reached`` is never success: it fails S1 and its estimate still counts for
accuracy, as the available output (decision of 2026-10-08).
"""

from collections import Counter
from collections.abc import Sequence
from dataclasses import asdict
from itertools import combinations
from pathlib import Path
from typing import Any

import numpy as np

from sandbox_aero.study.adequacy import (
    SelectionCandidate,
    decide_a5,
    select_conditionally,
)
from sandbox_aero.study.campaign_events import (
    STATISTICAL_STATUSES,
    EventRule,
    MethodRecord,
    score_campaign,
)
from sandbox_aero.study.config import ConditionSpec, StudyConfig
from sandbox_aero.study.methodology_assessment import assess_methodology
from sandbox_aero.study.monte_carlo_precision import mean_t_interval, wilson_interval
from sandbox_aero.study.requirement_rules import judge_rate
from sandbox_aero.study.run_outputs import (
    artifact_hashes,
    code_provenance,
    utc_now,
    write_new_csv,
    write_new_json,
)

FIXED_BUDGET_METHOD = "fixed_budget"
COST_QUANTILES = (0.0, 0.25, 0.5, 0.75, 1.0)


def evaluate_condition(
    *, config: StudyConfig, condition: ConditionSpec, records: Sequence[MethodRecord]
) -> dict[str, Any]:
    if condition.reference is None:
        raise ValueError(f"condition {condition.name} has no reference r")
    rule = EventRule(condition.reference.value, config.rules.relative_precision)
    rows = _rows_by_method(records, [m.name for m in config.methods])
    campaign_count = len(next(iter(rows.values())))
    costs = {name: np.array([r.cost for r in items], dtype=float) for name, items in rows.items()}
    methods = []
    for spec in config.methods:
        entry = _evaluate_method(config, rule, rows[spec.name], costs)
        a5 = decide_a5(
            eligible=spec.eligible_for_a5,
            compatible=True,
            technically_valid=entry["technically_valid"],
            requirements={k: v["outcome"] for k, v in entry["requirements"].items()},
            accuracy=config.rules.accuracy,
        )
        methods.append({**_identity(spec), **entry, "a5": _a5_fields(config, condition, a5)})
    excluded = []
    for spec in config.excluded_methods:
        a5 = decide_a5(eligible=True, compatible=False, technically_valid=True, requirements={})
        if a5.state != spec.a5_state:
            raise ValueError(f"{spec.name}: declared A5 state disagrees with the rule")
        a5_fields = _a5_fields(config, condition, a5) | {"reason": spec.reason}
        excluded.append({**_identity(spec), "executed": False, "a5": a5_fields})
    candidates = [
        SelectionCandidate(m["name"], m["a5"]["state"], m["cost"]["total"], campaign_count)
        for m in methods
        if m["eligible_for_a5"]
    ]
    return {
        "condition": condition.name,
        "index": condition.index,
        "n_max": condition.n_max,
        "reference": rule.reference,
        "half_width_target": rule.half_width_target,
        "campaign_count": campaign_count,
        "methods": methods,
        "excluded_methods": excluded,
        "selection": {
            "rule": "lowest mean realized cost among adequate eligible methods; exact ties all "
            "win (delta = 0); family is informative only",
            "comparison_set": [c.method for c in candidates],
            "winners": list(select_conditionally(candidates)),
        },
        "pairwise_cost_differences": [
            {"first": a, "second": b, **asdict(mean_t_interval(costs[a] - costs[b]))}
            for a, b in combinations([m.name for m in config.methods], 2)
        ],
    }


def _evaluate_method(
    config: StudyConfig,
    rule: EventRule,
    rows: list[MethodRecord],
    costs: dict[str, np.ndarray],
) -> dict[str, Any]:
    rules = config.rules
    events = [score_campaign(row, rule) for row in rows]
    n = len(rows)

    def rate(flags, requirement):
        return asdict(judge_rate(sum(flags), n, requirement, rules.rate_confidence_level))

    with_interval = [e.contains_reference for e in events if e.interval_available]
    errors = np.array([r.estimate - rule.reference for r in rows if r.estimate is not None])
    method_costs = costs[rows[0].method]
    cost: dict[str, Any] = {
        "unit": "scenario_calls",
        "cost_status": "realized",
        "baseline": f"{FIXED_BUDGET_METHOD} with n_max of the condition",
        "total": int(method_costs.sum()),
        "mean": asdict(mean_t_interval(method_costs, rules.mean_confidence_level)),
        "median": float(np.median(method_costs)),
        "quantiles": {str(q): float(np.quantile(method_costs, q)) for q in COST_QUANTILES},
        "paired_difference_vs_fixed": None,
    }
    if FIXED_BUDGET_METHOD in costs and rows[0].method != FIXED_BUDGET_METHOD:
        difference = method_costs - costs[FIXED_BUDGET_METHOD]
        cost["paired_difference_vs_fixed"] = asdict(
            mean_t_interval(difference, rules.mean_confidence_level)
        )
    return {
        "campaigns": n,
        "status_counts": dict(Counter(r.status for r in rows)),
        "technically_valid": all(r.status in STATISTICAL_STATUSES for r in rows),
        "requirements": {
            "S1": rate((e.completed for e in events), rules.s1),
            "S2": rate((e.declared_uncertainty for e in events), rules.s2),
            "accuracy": rate((e.accurate for e in events), rules.accuracy),
        },
        "diagnostics": {
            "interval_available": len(with_interval),
            "conditional_containment": None
            if not with_interval
            else {
                "successes": sum(with_interval),
                "total": len(with_interval),
                "rate": sum(with_interval) / len(with_interval),
                "wilson": wilson_interval(
                    sum(with_interval), len(with_interval), rules.rate_confidence_level
                ),
            },
        },
        "cost": cost,
        "error_vs_reference": None
        if errors.size == 0
        else {
            "estimates_available": int(errors.size),
            "signed": asdict(mean_t_interval(errors, rules.mean_confidence_level)),
            "absolute": asdict(mean_t_interval(np.abs(errors), rules.mean_confidence_level)),
        },
    }


def _rows_by_method(
    records: Sequence[MethodRecord], methods: list[str]
) -> dict[str, list[MethodRecord]]:
    rows: dict[str, list[MethodRecord]] = {name: [] for name in methods}
    for record in records:
        if record.method in rows:
            rows[record.method].append(record)
    ids = None
    for name, items in rows.items():
        items.sort(key=lambda r: r.campaign_id)
        current = [r.campaign_id for r in items]
        if not current or current != list(range(1, len(current) + 1)):
            raise ValueError(f"{name}: records must cover campaigns 1..k exactly once")
        if ids is not None and current != ids:
            raise ValueError("methods must share the same campaigns (pairing)")
        ids = current
    return rows


def _identity(spec) -> dict[str, Any]:
    return {
        "name": spec.name,
        "label": spec.label,
        "role": spec.role,
        "family": spec.family,
        "eligible_for_a5": getattr(spec, "eligible_for_a5", True),
    }


def _a5_fields(config: StudyConfig, condition: ConditionSpec, a5) -> dict[str, Any]:
    return {
        "state": a5.state,
        "reason": a5.reason,
        "limitations": list(a5.limitations),
        "recommended_action": a5.recommended_action,
        "condition": condition.name,
        "contract_version": config.protocol_version,
        "cost_status": "realized",
    }


def table_rows(evaluation: dict[str, Any]) -> list[dict[str, Any]]:
    """Flat view, one row per condition and method, for quick reading."""
    rows = []
    for condition in evaluation["conditions"]:
        winners = set(condition["selection"]["winners"])
        for method in condition["methods"]:
            row = {"condition": condition["condition"], "method": method["name"]}
            row |= {"label": method["label"], "family": method["family"], "role": method["role"]}
            for name, judgement in method["requirements"].items():
                row[f"{name}_rate"] = judgement["rate"]
                row[f"{name}_wilson_lower"] = judgement["wilson"][0]
                row[f"{name}_wilson_upper"] = judgement["wilson"][1]
                row[f"{name}_outcome"] = judgement["outcome"]
            row["cost_mean"] = method["cost"]["mean"]["mean"]
            row["a5_state"] = method["a5"]["state"] or method["a5"]["reason"]
            row["recommended_action"] = method["a5"]["recommended_action"]
            row["selected"] = method["name"] in winners
            rows.append(row)
    return rows


def evaluate_study(
    config: StudyConfig, records_by_condition: dict[str, Sequence[MethodRecord]]
) -> dict[str, Any]:
    """Per-condition evaluation plus the methodology assessment on the same data."""
    evaluation = {
        "protocol_version": config.protocol_version,
        "rules": {
            "relative_precision": config.rules.relative_precision,
            "rate_confidence_level": config.rules.rate_confidence_level,
            "mean_confidence_level": config.rules.mean_confidence_level,
            "requirements": {k: asdict(v) for k, v in config.rules.requirements().items()},
            "S2_event": "interval available and h <= d * (1 + relative_precision)",
            "accuracy_event": "estimate available and |estimate - r| <= d",
        },
        "conditions": [
            evaluate_condition(
                config=config, condition=condition, records=records_by_condition[condition.name]
            )
            for condition in config.conditions
        ],
    }
    evaluation["methodology_assessment"] = assess_methodology(config, evaluation)
    return evaluation


def write_evaluation(
    evaluation: dict[str, Any], output_dir: Path, *, inputs: dict[str, Any]
) -> Path:
    output_dir.mkdir(parents=True, exist_ok=False)
    write_new_json(output_dir / "summary.json", evaluation)
    write_new_csv(output_dir / "table.csv", table_rows(evaluation))
    manifest = {
        "completed_at": utc_now(),
        "inputs": inputs,
        "code": code_provenance(),
        "artifacts": artifact_hashes(output_dir, ["summary.json", "table.csv"]),
    }
    return write_new_json(output_dir / "manifest.json", manifest)
