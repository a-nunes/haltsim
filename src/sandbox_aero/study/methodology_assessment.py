"""Assessment of the methodology itself (author decision of 2026-10-19).

It is research evaluation, not a step of use nor a contract item (v1.0 §3); the frozen
contracts of the final rounds still call it U29.

Pure post-processing of ``evaluate_study`` output, with the same recorded data.
A recommendation error is a recommended criterion whose observed accuracy rate is
below the tolerated limit τ of accuracy (93% in the dissertation rounds) in that
condition. Each practice and ablation
piece records the recommendation, whether it is an error and its mean cost.
"""

from collections.abc import Mapping, Sequence
from typing import Any

from sandbox_aero.study.adequacy import ADEQUATE, decide_a5
from sandbox_aero.study.config import StudyConfig
from sandbox_aero.study.requirement_rules import judge_interval

# The real rule has no A5 eligibility but stays practice 1 (decision 2026-10-30, item 10).
ASAPY_METHODS = ("asapy_basic_stop", "asapy_relative_change")
NOMINAL_INDEX = 0  # A3 U08: condition 0 is nominal
# "Trust the criterion" uses the S1 point rate over the statistical criteria only:
# AsaPy-i already is practice 1 (author decision, 2026-10-20).
NATIVE_STOP_FLOOR = 0.90


def assess_methodology(config: StudyConfig, evaluation: Mapping[str, Any]) -> dict[str, Any]:
    floor = config.rules.accuracy.tolerance
    conditions = {c["condition"]: c for c in evaluation["conditions"]}
    nominal = next((c for c in conditions.values() if c["index"] == NOMINAL_INDEX), None)
    nominal_choice = None if nominal is None else tuple(nominal["selection"]["winners"])
    decisions: dict[str, dict[str, Any]] = {}
    for name, condition in conditions.items():
        eligible = [m for m in condition["methods"] if m["eligible_for_a5"]]
        by_name = {m["name"]: m for m in condition["methods"]}
        asapy = next((name for name in ASAPY_METHODS if name in by_name), None)
        choices = {
            "methodology": tuple(condition["selection"]["winners"]),
            "practice_asapy_always": None if asapy is None else (asapy,),
            "practice_trust_the_criterion": _cheapest(
                [
                    m
                    for m in eligible
                    if m["name"] not in ASAPY_METHODS
                    and m["requirements"]["S1"]["rate"] >= NATIVE_STOP_FLOOR
                ]
            ),
            "ablation_without_wilson": _cheapest(
                [m for m in eligible if _point_estimate_state(config, m) == ADEQUATE]
            ),
            "ablation_without_s_before_p": _cheapest(eligible),
            "ablation_without_adverse_conditions": nominal_choice,
        }
        decisions[name] = {key: _outcome(choice, by_name, floor) for key, choice in choices.items()}
    return {
        "recommendation_error": f"recommended method with observed accuracy rate < {floor}",
        "trust_the_criterion_floor": NATIVE_STOP_FLOOR,
        "ablation_without_adverse_conditions_source": None
        if nominal is None
        else nominal["condition"],
        "conditions": decisions,
    }


def _cheapest(methods: Sequence[Mapping[str, Any]]) -> tuple[str, ...]:
    """Lowest mean cost; equal campaign counts make exact integer totals the tie rule."""
    if not methods:
        return ()
    lowest = min(m["cost"]["total"] for m in methods)
    return tuple(m["name"] for m in methods if m["cost"]["total"] == lowest)


def _point_estimate_state(config: StudyConfig, method: Mapping[str, Any]) -> str | None:
    """Same A5 rule, but each rate is judged by its point estimate (L = U = rate)."""
    requirements = config.rules.requirements()
    outcomes = {
        name: judge_interval(judgement["rate"], judgement["rate"], requirements[name])
        for name, judgement in method["requirements"].items()
    }
    return decide_a5(
        eligible=True,
        compatible=True,
        technically_valid=method["technically_valid"],
        requirements=outcomes,
        accuracy=requirements["accuracy"],
    ).state


def _outcome(
    choice: tuple[str, ...] | None, methods: Mapping[str, Mapping[str, Any]], floor: float
) -> dict[str, Any]:
    if choice is None:
        return {"recommendation": None, "applicable": False}
    picked = [methods[name] for name in choice if name in methods]
    return {
        "applicable": True,
        "recommendation": list(choice),
        "error": None
        if not picked
        else any(m["requirements"]["accuracy"]["rate"] < floor for m in picked),
        "accuracy_rates": {m["name"]: m["requirements"]["accuracy"]["rate"] for m in picked},
        "mean_costs": {m["name"]: m["cost"]["mean"]["mean"] for m in picked},
    }
