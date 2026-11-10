"""Derived values of the evidence contract (A3), each with its rule and its inputs.

Class "derivado" of the item classification: the tool computes the value, and the screen
shows it with the rule and the inputs. Each rule stays in its own module: ``EventRule``
(``d`` and the S2 bound), the campaign count rule of ``protocol_gates``, the comparison
set of ``protocol_registry`` and ``COST_STATUS_BY_MODE``. Pure functions: no files.
"""

from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from typing import Any

from sandbox_aero.reporting.campaign_results import COST_STATUS_BY_MODE
from sandbox_aero.study.campaign_events import EventRule
from sandbox_aero.study.config import StudyConfig, parse_study_config
from sandbox_aero.study.protocol_gates import (
    CAMPAIGN_COUNT_HORIZON,
    MODE,
    campaign_count_requirements,
    meets_campaign_count_rule,
    stable_campaign_count,
)
from sandbox_aero.study.protocol_registry import comparison_set, export_a3_config

AFTER_REFERENCE = "a calcular depois da referência"
NOT_WITHIN_HORIZON = f"a regra não vale até {CAMPAIGN_COUNT_HORIZON} campanhas"
NO_MODE = "falta o modo no A1.04"
EPSILON = "ε (relative_precision)"
CAMPAIGN_COUNT_RULE = (
    "Regra do Wilson: (a) o caso inconclusivo é impossível; (b) a largura fica abaixo de "
    "m − t para toda taxa observada entre t e m (docs/decisions/2026-10-19-numero-de-campanhas.md)"
)


@dataclass(frozen=True)
class DerivedValue:
    item: str
    name: str
    rule: str
    inputs: Mapping[str, Any]
    value: Any


def derived_values(registry: Mapping[str, Any]) -> tuple[DerivedValue, ...]:
    """Derived values of the registry.

    An invalid execution configuration raises one of ``protocol_gates.CONFIG_ERRORS``;
    Gate 3 reports the same error as a pending.
    """
    config = parse_study_config(export_a3_config(registry))
    return (
        *_condition_values(config),
        *_campaign_count_values(config),
        DerivedValue(
            "U04",
            "Conjunto de comparação",
            "Fichas elegíveis à declaração (A2.06) que rodam, sem incompativel_com_perfil "
            "(A2.05), na ordem das fichas",
            {"fichas no A2": len(registry["a2"]["metodos"])},
            comparison_set(registry),
        ),
        _cost_status(registry),
    )


def _condition_values(config: StudyConfig) -> Iterator[DerivedValue]:
    epsilon = config.rules.relative_precision
    for condition in config.conditions:
        if condition.reference is None:
            r = d = bound = AFTER_REFERENCE
        else:
            rule = EventRule(condition.reference.value, epsilon)
            r, d, bound = rule.reference, rule.half_width_target, rule.declared_uncertainty_bound
        yield DerivedValue(
            "U06",
            f"Semi-largura alvo d, condição {condition.name}",
            "d = ε·r",
            {EPSILON: epsilon, "r": r},
            d,
        )
        yield DerivedValue(
            "U10",
            f"Limite de aceitação da incerteza declarada, condição {condition.name}",
            "h ≤ d·(1+ε)",
            {"d": d, EPSILON: epsilon},
            bound,
        )


def _campaign_count_values(config: StudyConfig) -> Iterator[DerivedValue]:
    confidence = config.rules.rate_confidence_level
    for name, requirement in campaign_count_requirements(config).items():
        inputs = {
            "m": requirement.target,
            "t": requirement.tolerance,
            "rate_confidence_level": confidence,
        }
        minimum = stable_campaign_count(requirement, confidence, horizon=CAMPAIGN_COUNT_HORIZON)
        yield DerivedValue(
            "U14",
            f"Número mínimo de campanhas ({name})",
            f"{CAMPAIGN_COUNT_RULE}; o mínimo vale para todo número até {CAMPAIGN_COUNT_HORIZON}",
            inputs,
            NOT_WITHIN_HORIZON if minimum is None else minimum,
        )
        yield DerivedValue(
            "U14",
            f"campaigns.count cumpre a regra ({name})",
            CAMPAIGN_COUNT_RULE,
            {**inputs, "campaigns.count": config.campaign_count},
            meets_campaign_count_rule(config.campaign_count, requirement, confidence),
        )


def _cost_status(registry: Mapping[str, Any]) -> DerivedValue:
    condition = (registry.get("a1") or {}).get("evaluated_condition")
    mode = condition.get(MODE) if isinstance(condition, dict) else None
    rule = "; ".join(f"{name} → {status}" for name, status in COST_STATUS_BY_MODE.items())
    status = COST_STATUS_BY_MODE.get(mode, NO_MODE) if isinstance(mode, str) else NO_MODE
    return DerivedValue("U16", "cost_status", f"Pelo modo: {rule}", {"modo (A1.04)": mode}, status)
