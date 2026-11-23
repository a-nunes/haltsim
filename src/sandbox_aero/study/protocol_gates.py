"""Automatic checks of Gates 1, 2 and 3 (v1.0 §8) over a study registry.

Each check returns the pendings that block the Gate: the methodology item, a short
Portuguese message in plain words and the v1.0 section. The message names the field,
never its code; the item and the section go apart. A check confirms presence and
consistency only; a person approves the Gate (decision D2). The checks read the
registry and write nothing. ``required_fields`` gives the fields that each check
requires, so a form marks them.
"""

from bisect import bisect_left, bisect_right
from collections.abc import Iterator, Mapping
from dataclasses import replace
from typing import Any

from sandbox_aero.study.adequacy import INCOMPATIBLE
from sandbox_aero.study.config import StudyConfig, parse_study_config
from sandbox_aero.study.execution_completeness import gaps_by_section, setting_gaps
from sandbox_aero.study.monte_carlo_precision import wilson_interval
from sandbox_aero.study.paired_campaign import prepare_methods
from sandbox_aero.study.protocol_registry import JUSTIFICATIONS, card_label, export_a3_config
from sandbox_aero.study.protocol_schema import (
    A1_FIELDS,
    CARD_FIELDS,
    EVALUATION_MODES,
    MISSING,
    PROTOCOL_FIELDS,
    U_ITEMS,
    Artifact,
    FieldSpec,
    Pending,
    SettingGap,
    is_missing,
    parameter_parts,
    validate_value,
)
from sandbox_aero.study.requirement_rules import RateRequirement

# Horizon of the stable campaign count that Gate 3 shows (U14).
CAMPAIGN_COUNT_HORIZON = 10_000
UNCERTAIN = "incerta"
MODE = "mode"
COST_UNIT = "cost_unit"
# Errors of an invalid configuration; any other exception is a technical failure.
CONFIG_ERRORS = (ValueError, KeyError, TypeError)

_A1 = {spec.key: spec for spec in A1_FIELDS}
_CARD = {spec.key: spec for spec in CARD_FIELDS}
_U_SECTIONS = {item.id: item.section for item in U_ITEMS}
_CONDITION = _A1["evaluated_condition"]
_BUDGET = _A1["budget"]
_CONDITION_WITHOUT_MODE = replace(
    _CONDITION, parts=tuple(part for part in _CONDITION.parts if part.key != MODE)
)
_BUDGET_WITHOUT_COST = replace(
    _BUDGET, parts=tuple(part for part in _BUDGET.parts if part.key != COST_UNIT)
)
# Gate 1 items (v1.0 §8) and the A1 fields that define them. The mode of A1.04 is G1.06;
# the cost unit of A1.07 is G1.08; the ceiling conduct of G1.07 is A1.08.
GATE1_FIELDS: tuple[tuple[str, FieldSpec], ...] = (
    ("G1.01", _A1["sampling_unit"]),
    ("G1.02", _A1["estimand"]),
    ("G1.03", _A1["supported_decision"]),
    ("G1.04", _A1["quality_target"]),
    ("G1.05", _CONDITION_WITHOUT_MODE),
    ("G1.07", _BUDGET_WITHOUT_COST),
    ("G1.07", _A1["cap_and_fallback"]),
    ("G1.09", _A1["stop_consequences"]),
    ("G1.10", _A1["domain_limits"]),
)
# Gate 2 order (v1.0 §8): role, terminal objective, scope of the adequacy statement;
# compatibility if eligible.
GATE2_KEYS = ("identifier", "role", "terminal_objective", "eligible_for_a5")
PARAMETERS = "parameters"  # A2.04: U06 of Gate 3 needs the parameters without a default
CONFIG_REFUSED = (
    "O HaltSim recusou um valor da configuração de execução. Confira os valores do "
    "cenário, do plano da referência, das condições, dos requisitos e das campanhas."
)


def required_fields(artifact: Artifact, values: Mapping[str, Any]) -> frozenset[str]:
    """Ids of the fields of ``artifact`` that its Gate check requires a person to fill.

    ``values`` are the saved or shown values: the A1, one method sheet or the protocol
    part of the A3. A sheet requires the compatibility only when it is eligible, and the
    parameters because Gate 3 (U06) builds the procedure from them.
    """
    match artifact:
        case Artifact.A1:
            return frozenset(spec.id for _, spec in GATE1_FIELDS)
        case Artifact.A2:
            keys = (*_card_keys(values), PARAMETERS)
            return frozenset(_CARD[key].id for key in keys)
        case Artifact.A3:
            return frozenset(spec.id for spec in PROTOCOL_FIELDS)
    raise ValueError(f"unknown artifact: {artifact}")


def _card_keys(card: Mapping[str, Any]) -> tuple[str, ...]:
    eligible = card.get("eligible_for_a5") is True
    return (*GATE2_KEYS, "compatibility") if eligible else GATE2_KEYS


def check_gate1(registry: Mapping[str, Any]) -> tuple[Pending, ...]:
    """Gate 1, sufficient profile: the ten items G1.01–G1.10 of the A1."""
    a1 = registry.get("a1") or {}
    condition, budget = a1.get(_CONDITION.key), a1.get(_BUDGET.key)
    view = {
        **a1,
        _CONDITION.key: _without(condition, MODE),
        _BUDGET.key: _without(budget, COST_UNIT),
    }
    pendings = [
        Pending(item, pending.message, f"§8, {pending.section}", spec.id)
        for item, spec in GATE1_FIELDS
        for pending in _validate(spec, view)
    ]
    if _part(condition, MODE) not in EVALUATION_MODES:
        pendings.append(
            Pending(
                "G1.06",
                f"{_CONDITION.label}: escolha o modo, parada operacional ou replay.",
                f"§8, {_CONDITION.section}",
                _CONDITION.id,
            )
        )
    cost_unit = _part(budget, COST_UNIT)
    if not (isinstance(cost_unit, str) and cost_unit.strip()):
        pendings.append(
            Pending(
                "G1.08",
                f"{_BUDGET.label}: falta preencher a unidade de custo.",
                f"§8, {_BUDGET.section}",
                _BUDGET.id,
            )
        )
    return (*pendings, *_budget_pendings(budget))


def check_gate2(registry: Mapping[str, Any]) -> tuple[Pending, ...]:
    """Gate 2, comparability and prospective eligibility (v1.0 §8)."""
    cards = (registry.get("a2") or {}).get("metodos") or []
    if not cards:
        return (Pending("A2", "Crie pelo menos uma ficha de método.", "§8, §7.2"),)
    pendings = [
        pending
        for number, card in enumerate(cards, start=1)
        for pending in card_pendings(card, number)
    ]
    return (*pendings, *_comparability_pendings(cards))


def check_gate3(registry: Mapping[str, Any]) -> tuple[Pending, ...]:
    """Gate 3, freezable protocol (v1.0 §7.3 and §8): the pre-check plus ``r`` (U01).

    Each condition needs its reference ``r``, which T4 runs and records.
    """
    try:
        config = parse_study_config(export_a3_config(registry))
    except CONFIG_ERRORS:
        return precheck_gate3(registry)  # it reports the invalid configuration
    return (*precheck_gate3(registry), *_reference_pendings(config))


def precheck_gate3(registry: Mapping[str, Any]) -> tuple[Pending, ...]:
    """Gate 3 without the missing references ``r``; it guides the filling of the A3.

    The protocol fields come from the schema. The execution configuration must parse;
    then the method parameters of
    each condition with ``r`` must be valid (U06), with checks of U14, U26 and U08.
    """
    protocol = (registry.get("a3") or {}).get("protocolo") or {}
    pendings = [pending for spec in PROTOCOL_FIELDS for pending in _validate(spec, protocol)]
    gaps = setting_gaps((registry.get("a3") or {}).get("execucao"))
    if gaps:
        return (*pendings, *gap_pendings(gaps))
    try:
        config = parse_study_config(export_a3_config(registry))
    except CONFIG_ERRORS as error:
        detail = f"{type(error).__name__}: {error}"
        return (*pendings, Pending("A3", CONFIG_REFUSED, "§7.3", detail=detail))
    return (
        *pendings,
        *_parameter_pendings(config),
        *_campaign_count_pendings(config),
        *_expectation_pendings(config, protocol.get("prior_expectations")),
        *_seed_pendings(config, protocol.get("used_seed_purposes")),
    )


def gap_pendings(gaps: tuple[SettingGap, ...]) -> tuple[Pending, ...]:
    """One pending per section of the configuration with absent or malformed values.

    The message lists the configuration keys; an adapter names them from ``gaps``.
    """
    return tuple(
        Pending(
            "A3",
            f"Faltam valores ou há valores fora do formato na seção {section} da "
            f"configuração de execução: {', '.join(dict.fromkeys(gap.key for gap in items))}.",
            "§7.3",
            section,
            items,
        )
        for section, items in gaps_by_section(gaps).items()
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


def _part(value: Any, key: str) -> Any:
    return value.get(key) if isinstance(value, dict) else None


def _without(value: Any, key: str) -> Any:
    if not isinstance(value, dict):
        return value
    return {name: part for name, part in value.items() if name != key}


def _budget_pendings(budget: Any) -> Iterator[Pending]:
    if not isinstance(budget, dict):
        return
    n_min, n_max, batch = (budget.get(key) for key in ("n_min", "n_max", "batch_size"))
    if isinstance(n_min, int) and isinstance(n_max, int) and n_min > n_max:
        message = (
            f"{_BUDGET.label}: o tamanho mínimo ({n_min}) é maior que o teto de execuções "
            f"({n_max})."
        )
        yield Pending("G1.07", message, "§8, §7.1", _BUDGET.id)
    if isinstance(batch, int) and batch < 1:
        message = f"{_BUDGET.label}: o tamanho do lote precisa ser pelo menos 1."
        yield Pending("G1.07", message, "§8, §7.1", _BUDGET.id)


def card_pendings(card: Mapping[str, Any], number: int) -> tuple[Pending, ...]:
    """Gate 2 pendings of one method sheet at ``number``; G2.C1 needs the whole set."""
    return tuple(_card_pendings(card, card_label(card, number)))


def _card_pendings(card: Mapping[str, Any], name: str) -> Iterator[Pending]:
    eligible = card.get("eligible_for_a5") is True
    for key in _card_keys(card):
        for pending in _validate(_CARD[key], card):
            yield replace(pending, message=f"{name}: {pending.message}")
    compatibility = card.get("compatibility")
    justification = (card.get(JUSTIFICATIONS) or {}).get("compatibility")
    # shortcut: the A3 hypothesis is found by the word "hipótese" in the A2.05
    # justification (schema help); a separate field would need a schema change.
    if eligible and compatibility == UNCERTAIN and "hipótese" not in str(justification).casefold():
        yield Pending(
            "G2.05",
            f"{name}: a compatibilidade é incerta. Registre a hipótese que o contrato "
            "avalia na justificativa da compatibilidade preliminar.",
            "§8, §7.2",
            _CARD["compatibility"].id,
        )
    if not eligible and compatibility == INCOMPATIBLE:
        yield Pending(
            "A2.05",
            f"{name}: só um método elegível à declaração de adequação pode ser incompatível "
            "com o perfil. Um método fora do escopo da declaração fica no registro de "
            "resultados, no papel declarado.",
            "§8, §7.2",
            _CARD["compatibility"].id,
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
            f"comparabilidade no objetivo terminal de: {', '.join(missing)}.",
            "§8, §7.2",
            _CARD["terminal_objective"].id,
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
    """U06: the parameters without a default, then, per condition with ``r``, the procedure.

    ``prepare_methods`` needs ``r`` to derive ``d``. A method with a missing parameter is
    not built: the pending names the parameter.
    """
    field = _CARD[PARAMETERS].id
    complete = []
    for method in config.methods:
        parameters = method.parameters or {}
        missing = [
            part.key
            for part in parameter_parts(method.name)
            if part.required and is_missing(parameters.get(part.key))
        ]
        if not missing:
            complete.append(method)
            continue
        yield Pending(
            "U06",
            f"{method.label}: faltam parâmetros do método ({', '.join(missing)}).",
            _U_SECTIONS["U06"],
            field,
            tuple(SettingGap(PARAMETERS, key, MISSING, method.label) for key in missing),
        )
    for condition in config.conditions:
        if condition.reference is None:
            continue
        for method in complete:
            try:
                prepare_methods(config.select(conditions=None, methods=(method.name,)), condition)
            except CONFIG_ERRORS as error:
                yield Pending(
                    "U06",
                    f"{method.label}, condição {condition.name}: o método recusa um dos "
                    "parâmetros. Confira os parâmetros na ficha do método.",
                    _U_SECTIONS["U06"],
                    field,
                    detail=f"{type(error).__name__}: {error}",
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
                    "U26",
                )


def _seed_pendings(config: StudyConfig, used_purposes: Any) -> Iterator[Pending]:
    if isinstance(used_purposes, list) and config.campaign_purpose in used_purposes:
        yield Pending(
            "U08",
            f"O propósito de semente da campanha ({config.campaign_purpose}) já foi usado. "
            "Use um ramo novo.",
            _U_SECTIONS["U08"],
            "U08",
        )


def _thousands(value: int) -> str:
    return f"{value:,}".replace(",", ".")
