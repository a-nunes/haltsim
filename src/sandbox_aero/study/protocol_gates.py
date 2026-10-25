"""Automatic checks of Gates 1, 2 and 3 (v0.3 §6) over a study registry.

Each check returns the pendings that block the Gate: the methodology item, a short
Portuguese message and the v0.3 section. A check confirms presence and consistency
only; a person approves the Gate (decision D2). The checks read the registry and
write nothing.
"""

from bisect import bisect_left, bisect_right
from collections.abc import Iterator, Mapping
from dataclasses import replace
from typing import Any

from sandbox_aero.study.adequacy import INCOMPATIBLE
from sandbox_aero.study.config import StudyConfig, parse_study_config
from sandbox_aero.study.monte_carlo_precision import wilson_interval
from sandbox_aero.study.paired_campaign import prepare_methods
from sandbox_aero.study.protocol_registry import JUSTIFICATIONS, card_label, export_a3_config
from sandbox_aero.study.protocol_schema import (
    A1_FIELDS,
    CARD_FIELDS,
    EVALUATION_MODES,
    PROTOCOL_FIELDS,
    U_ITEMS,
    FieldSpec,
    Pending,
    validate_value,
)
from sandbox_aero.study.requirement_rules import RateRequirement

# Horizon of the stable campaign count that Gate 3 shows (U14).
CAMPAIGN_COUNT_HORIZON = 10_000
UNCERTAIN = "incerta"
MODE = "mode"
# Errors of an invalid configuration; any other exception is a technical failure.
CONFIG_ERRORS = (ValueError, KeyError, TypeError)

_A1 = {spec.key: spec for spec in A1_FIELDS}
_CARD = {spec.key: spec for spec in CARD_FIELDS}
_U_SECTIONS = {item.id: item.section for item in U_ITEMS}
_CONDITION = _A1["evaluated_condition"]
_CONDITION_WITHOUT_MODE = replace(
    _CONDITION, parts=tuple(part for part in _CONDITION.parts if part.key != MODE)
)
# Gate 1 items and the A1 fields that define them (item classification, §3.12). The
# mode of A1.06 is G1.06; the fallback of G1.07 is A1.12.
GATE1_FIELDS: tuple[tuple[str, FieldSpec], ...] = (
    ("G1.01", _A1["sampling_unit"]),
    ("G1.02", _A1["estimand"]),
    ("G1.03", _A1["supported_decision"]),
    ("G1.04", _A1["quality_target"]),
    ("G1.05", _CONDITION_WITHOUT_MODE),
    ("G1.07", _A1["budget"]),
    ("G1.07", _A1["cap_and_fallback"]),
    ("G1.08", _A1["cost_unit"]),
    ("G1.09", _A1["early_stop_consequence"]),
    ("G1.10", _A1["domain_limits"]),
)
# Gate 2 order (v0.3 §6): role, terminal objective, A5 scope; compatibility if eligible.
GATE2_KEYS = ("identifier", "role", "terminal_objective", "eligible_for_a5")


def check_gate1(registry: Mapping[str, Any]) -> tuple[Pending, ...]:
    """Gate 1, sufficient profile: the ten items G1.01–G1.10 of the A1."""
    a1 = registry.get("a1") or {}
    condition = a1.get(_CONDITION.key)
    mode = condition.get(MODE) if isinstance(condition, dict) else None
    view = {**a1, _CONDITION.key: _without_mode(condition)}
    pendings = [
        Pending(item, f"{spec.id}: {pending.message}", f"§6, {pending.section}")
        for item, spec in GATE1_FIELDS
        for pending in _validate(spec, view)
    ]
    if mode not in EVALUATION_MODES:
        pendings.append(
            Pending(
                "G1.06",
                "A1.06: escolha o modo parada operacional (operational_stop) ou replay.",
                f"§6, {_CONDITION.section}",
            )
        )
    return (*pendings, *_budget_pendings(a1.get("budget")))


def check_gate2(registry: Mapping[str, Any]) -> tuple[Pending, ...]:
    """Gate 2, comparability and prospective eligibility (v0.3 §4.3 and §6)."""
    cards = (registry.get("a2") or {}).get("metodos") or []
    if not cards:
        return (Pending("A2", "Crie pelo menos um cartão de método.", "§6, §5.2"),)
    pendings = [
        pending
        for number, card in enumerate(cards, start=1)
        for pending in card_pendings(card, number)
    ]
    return (*pendings, *_comparability_pendings(cards))


def check_gate3(registry: Mapping[str, Any]) -> tuple[Pending, ...]:
    """Gate 3, freezable protocol (v0.3 §5.3 and §6): the pre-check plus ``r`` (U01).

    Each condition needs its reference ``r``, which T4 runs and records.
    """
    try:
        config = parse_study_config(export_a3_config(registry))
    except CONFIG_ERRORS:
        return precheck_gate3(registry)  # it reports the invalid configuration
    return (*precheck_gate3(registry), *_reference_pendings(config))


def precheck_gate3(registry: Mapping[str, Any]) -> tuple[Pending, ...]:
    """Gate 3 without the missing references ``r``; it guides the filling of the A3.

    The protocol fields come from the schema; U12 there gives the reason of each unused
    extension. The execution configuration must parse; then the method parameters of
    each condition with ``r`` must be valid (U06), with checks of U14, U26 and U08.
    """
    protocol = (registry.get("a3") or {}).get("protocolo") or {}
    pendings = [pending for spec in PROTOCOL_FIELDS for pending in _validate(spec, protocol)]
    try:
        config = parse_study_config(export_a3_config(registry))
    except CONFIG_ERRORS as error:
        message = f"A configuração de execução é inválida: {type(error).__name__}: {error}"
        return (*pendings, Pending("A3", message, "§5.3"))
    return (
        *pendings,
        *_parameter_pendings(config),
        *_campaign_count_pendings(config),
        *_expectation_pendings(config, protocol.get("prior_expectations")),
        *_seed_pendings(config, protocol.get("used_seed_purposes")),
    )


def campaign_count_requirements(config: StudyConfig) -> dict[str, RateRequirement]:
    """Requirements under the campaign count rule (U14): three outcomes, ``t < m``."""
    return {
        name: requirement
        for name, requirement in config.rules.requirements().items()
        if requirement.tolerance < requirement.target
    }


def inconclusive_possible(
    count: int, requirement: RateRequirement, confidence_level: float
) -> bool:
    """Rule (a) fails: some success count ``k`` in 0..count gives ``L < t`` and ``U >= m``.

    Wilson bounds grow with ``k``, so the smallest ``k`` with ``U >= m`` has the lowest
    ``L`` among the ``k`` with ``U >= m``; checking it alone is exact.
    """
    m, t = requirement.target, requirement.tolerance
    first_high = bisect_left(
        range(count + 1), m, key=lambda k: wilson_interval(k, count, confidence_level)[1]
    )
    return wilson_interval(first_high, count, confidence_level)[0] < t


def max_band_width(
    count: int, requirement: RateRequirement, confidence_level: float
) -> float | None:
    """Widest Wilson interval among the ``k`` with ``t <= k/count <= m``; None if none.

    The Wilson width grows as ``k/count`` approaches 1/2, so the widest interval of the
    band is at the ``k`` of the band closest to ``count/2``.
    """
    m, t = requirement.target, requirement.tolerance
    counts = range(count + 1)
    first = bisect_left(counts, t, key=lambda k: k / count)
    last = bisect_right(counts, m, key=lambda k: k / count) - 1
    if first > last:
        return None
    lower, upper = wilson_interval(min(max(count // 2, first), last), count, confidence_level)
    return upper - lower


def meets_campaign_count_rule(
    count: int, requirement: RateRequirement, confidence_level: float
) -> bool:
    """Campaign count rule (docs/decisions/2026-10-19-numero-de-campanhas.md).

    (a) no success count gives the inconclusive case and (b) the Wilson width stays
    below ``m - t`` for every observed rate between ``t`` and ``m``.
    """
    width = max_band_width(count, requirement, confidence_level)
    narrow = width is None or width < requirement.target - requirement.tolerance
    return narrow and not inconclusive_possible(count, requirement, confidence_level)


def stable_campaign_count(
    requirement: RateRequirement, confidence_level: float, *, horizon: int
) -> int | None:
    """Smallest count from which the rule holds for every count up to ``horizon``."""
    if horizon < 1:
        raise ValueError("horizon must be >= 1")
    for count in range(horizon, 0, -1):
        if not meets_campaign_count_rule(count, requirement, confidence_level):
            return count + 1 if count < horizon else None
    return 1


def _validate(spec: FieldSpec, values: Mapping[str, Any]) -> tuple[Pending, ...]:
    justifications = values.get(JUSTIFICATIONS) or {}
    return validate_value(spec, values.get(spec.key), justification=justifications.get(spec.key))


def _without_mode(condition: Any) -> Any:
    if not isinstance(condition, dict):
        return condition
    return {key: value for key, value in condition.items() if key != MODE}


def _budget_pendings(budget: Any) -> Iterator[Pending]:
    if not isinstance(budget, dict):
        return
    n_min, n_max, batch = (budget.get(key) for key in ("n_min", "n_max", "batch_size"))
    if isinstance(n_min, int) and isinstance(n_max, int) and n_min > n_max:
        yield Pending("G1.07", f"A1.11: n_min ({n_min}) é maior que n_max ({n_max}).", "§6, §5.1")
    if isinstance(batch, int) and batch < 1:
        yield Pending("G1.07", "A1.11: o tamanho do lote precisa ser pelo menos 1.", "§6, §5.1")


def card_pendings(card: Mapping[str, Any], number: int) -> tuple[Pending, ...]:
    """Gate 2 pendings of one card at position ``number``; G2.C1 needs the whole set."""
    return tuple(_card_pendings(card, card_label(card, number)))


def _card_pendings(card: Mapping[str, Any], name: str) -> Iterator[Pending]:
    eligible = card.get("eligible_for_a5") is True
    keys = (*GATE2_KEYS, "compatibility") if eligible else GATE2_KEYS
    for key in keys:
        for pending in _validate(_CARD[key], card):
            yield Pending(pending.item, f"{name}: {pending.message}", pending.section)
    compatibility = card.get("compatibility")
    justification = (card.get(JUSTIFICATIONS) or {}).get("compatibility")
    # shortcut: the A3 hypothesis is found by the word "hipótese" in the A2.16
    # justification (schema help); a separate field would need a schema change.
    if eligible and compatibility == UNCERTAIN and "hipótese" not in str(justification).casefold():
        yield Pending(
            "G2.05",
            f"{name}: a compatibilidade é incerta. Registre na justificativa do A2.16 a "
            "hipótese que o A3 avalia.",
            "§6, §4.3",
        )
    if not eligible and compatibility == INCOMPATIBLE:
        yield Pending(
            "A2.16",
            f"{name}: só um método elegível ao A5 recebe incompativel_com_perfil. Um "
            "método fora do escopo do A5 fica no A4, no papel declarado.",
            "§6, §4.3",
        )


def _comparability_pendings(cards: list[Mapping[str, Any]]) -> Iterator[Pending]:
    """G2.C1: different terminal objectives in the comparison set need a justification."""
    compared = [
        (card_label(card, number), card)
        for number, card in enumerate(cards, start=1)
        if card.get("eligible_for_a5") is True and card.get("compatibility") != INCOMPATIBLE
    ]
    objectives = {card.get("terminal_objective") for _, card in compared} - {None}
    missing = [
        name
        for name, card in compared
        if not (card.get(JUSTIFICATIONS) or {}).get("terminal_objective")
    ]
    if len(objectives) > 1 and missing:
        yield Pending(
            "G2.C1",
            "O conjunto de comparação tem objetivos terminais diferentes. Justifique a "
            f"comparabilidade no A2.04 de: {', '.join(missing)}.",
            "§6, §4.2",
        )


def _reference_pendings(config: StudyConfig) -> Iterator[Pending]:
    for condition in config.conditions:
        if condition.reference is None:
            yield Pending(
                "U01",
                f"Condição {condition.name}: falta a referência r. Rode a referência e "
                "registre o valor.",
                _U_SECTIONS["U01"],
            )


def _parameter_pendings(config: StudyConfig) -> Iterator[Pending]:
    """U06 per condition with ``r``: ``prepare_methods`` needs ``r`` to derive ``d``."""
    for condition in config.conditions:
        if condition.reference is None:
            continue
        for method in config.methods:
            try:
                prepare_methods(config.select(conditions=None, methods=(method.name,)), condition)
            except CONFIG_ERRORS as error:
                yield Pending(
                    "U06",
                    f"{method.label}, condição {condition.name}: {type(error).__name__}: {error}",
                    _U_SECTIONS["U06"],
                )


def _campaign_count_pendings(config: StudyConfig) -> Iterator[Pending]:
    """U14 for each three-outcome requirement (tolerance below the target)."""
    confidence = config.rules.rate_confidence_level
    for name, requirement in campaign_count_requirements(config).items():
        if meets_campaign_count_rule(config.campaign_count, requirement, confidence):
            continue
        minimum = stable_campaign_count(requirement, confidence, horizon=CAMPAIGN_COUNT_HORIZON)
        advice = (
            f"o mínimo estável é {_thousands(minimum)} campanhas"
            if minimum is not None
            else f"a regra não vale até {_thousands(CAMPAIGN_COUNT_HORIZON)} campanhas"
        )
        yield Pending(
            "U14",
            f"{_thousands(config.campaign_count)} campanhas não cumprem a regra do Wilson "
            f"em {name} (m = {requirement.target}, t = {requirement.tolerance}): {advice}.",
            _U_SECTIONS["U14"],
        )


def _expectation_pendings(config: StudyConfig, expectations: Any) -> Iterator[Pending]:
    """U26: each eligible method that runs has an expectation in each condition."""
    expectations = expectations if isinstance(expectations, dict) else {}
    for method in config.methods:
        by_condition = expectations.get(method.label)
        by_condition = by_condition if isinstance(by_condition, dict) else {}
        for condition in config.conditions if method.eligible_for_a5 else ():
            if not str(by_condition.get(condition.name) or "").strip():
                yield Pending(
                    "U26",
                    f"{method.label}, condição {condition.name}: falta a expectativa prévia.",
                    _U_SECTIONS["U26"],
                )


def _seed_pendings(config: StudyConfig, used_purposes: Any) -> Iterator[Pending]:
    if isinstance(used_purposes, list) and config.campaign_purpose in used_purposes:
        yield Pending(
            "U08",
            f"O propósito de seed da campanha ({config.campaign_purpose}) já foi usado. "
            "Use um ramo novo.",
            _U_SECTIONS["U08"],
        )


def _thousands(value: int) -> str:
    return f"{value:,}".replace(",", ".")
