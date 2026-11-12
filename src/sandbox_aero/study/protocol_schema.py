"""Field schema of the methodology artifacts A1, A2 and A3 (v1.0 §7.1–§7.3).

One ``FieldSpec`` per methodology item is the single source for validation, forms and
Markdown export. Classes follow the revised item classification of 2026-10-25; the ten
"to confirm" items follow the prototype specification of 2026-10-21, §4.2 (decision D3).
Pure data and pure functions: no user interface, no files.
"""

from collections.abc import Iterable
from dataclasses import MISSING as NO_DEFAULT
from dataclasses import dataclass, fields
from enum import StrEnum
from functools import partial
from math import isfinite
from types import MappingProxyType
from typing import Any, get_type_hints

from sandbox_aero.reporting.campaign_results import COST_STATUS_BY_MODE
from sandbox_aero.sampling.plans import SAMPLING_METHODS
from sandbox_aero.study.config import (
    METHOD_ROLES,
    NOMINAL_ONLY_SCENARIOS,
    PROCEDURES,
    EvaluationRules,
    ReferencePlan,
    derived_parameters,
)
from sandbox_aero.study.engagement_adapter import ENGAGEMENT_RESPONSES
from sandbox_aero.study.requirement_rules import RateRequirement

EVALUATION_MODES = tuple(COST_STATUS_BY_MODE)  # operational_stop, replay (v1.0 §9)
COMPATIBILITY_VALUES = ("compativel", "incerta", "incompativel_com_perfil")


class Artifact(StrEnum):
    A1 = "A1"
    A2 = "A2"
    A3 = "A3"


class ItemClass(StrEnum):
    AUTOMATIC = "automático"
    DERIVED = "derivado"
    DECISION = "decisão"
    FREE_TEXT = "texto livre"


HUMAN_CLASSES = frozenset({ItemClass.DECISION, ItemClass.FREE_TEXT})


class FieldType(StrEnum):
    TEXT = "texto"
    NUMBER = "número"
    INTEGER = "inteiro"
    BOOLEAN = "booleano"
    ENUM = "enumeração"
    LIST = "lista"
    MAPPING = "mapa"


@dataclass(frozen=True)
class Part:
    """Fixed key of a composite value (for example, the mode inside A1.04).

    ``length`` fixes the number of items of a list part (a range has two). A part that
    is not ``required`` may stay empty: the core then uses its default. ``help`` says
    what the part means; the app shows it next to the name.
    """

    key: str
    label: str
    field_type: FieldType
    choices: tuple[str, ...] = ()
    item_type: FieldType | None = None  # type of the items of a list part
    length: int | None = None
    required: bool = True
    help: str = ""


@dataclass(frozen=True)
class FieldSpec:
    """One methodology item: identity, Portuguese text, class and value domain.

    ``choices`` are the allowed values of an enumeration (or of enumerated list items)
    and the allowed keys of a mapping. ``parts`` fix the keys of a mapping (or of each
    list item). ``item_type`` is the type of list items or of free mapping values.
    """

    id: str
    key: str
    artifact: Artifact
    gate: int
    label: str
    help: str
    item_class: ItemClass
    field_type: FieldType
    example: Any
    section: str
    choices: tuple[str, ...] = ()
    parts: tuple[Part, ...] = ()
    item_type: FieldType | None = None
    overridable: bool = False  # derived copy the person may rewrite (D3)

    @property
    def requires_justification(self) -> bool:
        return self.item_class is ItemClass.DECISION

    @property
    def editable(self) -> bool:
        return self.item_class in HUMAN_CLASSES or self.overridable

    @property
    def required(self) -> bool:
        """A person must fill it; automatic and derived values come from the tool."""
        return self.item_class in HUMAN_CLASSES


PARAMETER_TYPES = MappingProxyType({int: FieldType.INTEGER, float: FieldType.NUMBER})


def parameter_parts(method: str) -> tuple[Part, ...]:
    """Editable parameters of a method (A2.04): its procedure config fields, minus the
    parameters that the core derives per condition (``config.derived_parameters``)."""
    config_class, _ = PROCEDURES[method]
    return _dataclass_parts(config_class, without=derived_parameters(method))


def _dataclass_parts(
    config_class: type, *, without: frozenset[str] = frozenset()
) -> tuple[Part, ...]:
    """Numeric fields of a configuration dataclass; the label is the configuration key.

    A field with a default value is optional: an empty part keeps the default.
    """
    types = get_type_hints(config_class)
    return tuple(
        Part(
            field.name,
            field.name,
            PARAMETER_TYPES[types[field.name]],
            required=field.default is NO_DEFAULT and field.default_factory is NO_DEFAULT,
        )
        for field in fields(config_class)
        if field.name not in without
    )


def _key(key: str, field_type: FieldType, **kwargs: Any) -> Part:
    return Part(key, key, field_type, **kwargs)


# Execution configuration (a3.execucao) that config.parse_study_config reads. A label is
# the configuration key, as in the exported a3-config.json.
EXECUTION_TOP_PARTS = (
    _key("protocol_version", FieldType.TEXT),
    _key("master_seed", FieldType.INTEGER),
)
RANGE_LENGTH = 2  # a sampling range is [lower, upper]


def _range(key: str) -> Part:
    return _key(key, FieldType.LIST, item_type=FieldType.NUMBER, length=RANGE_LENGTH)


# The parts of the scenario section, by scenario kind (config.SCENARIO_PARSERS reads them).
# A new scenario kind is one explicit entry here and one parser in config.py; a test keeps
# the two lists equal. The shared parts come first, in every kind.
SCENARIO_SHARED_PARTS = (
    _key("label", FieldType.TEXT),
    _range("altitude_range_ft"),
    _range("speed_range_kt"),
    _key("sampling_method", FieldType.ENUM, choices=tuple(sorted(SAMPLING_METHODS))),
)
SCENARIO_KIND_PARTS = MappingProxyType(
    {
        "route": (
            _key("route_distance_nm", FieldType.NUMBER),
            _key("wind_mean_kt", FieldType.NUMBER),
            _key("wind_standard_deviation_kt", FieldType.NUMBER),
            _key("noise_sigma", FieldType.NUMBER),
        ),
        "engagement": (
            _key("response", FieldType.ENUM, choices=tuple(sorted(ENGAGEMENT_RESPONSES))),
        ),
        "radar": (_range("rcs_range_m2"),),
    }
)
# The kind is the key "kind"; its label names it apart from the kind of a condition.
SCENARIO_KIND = Part("kind", "scenario_kind", FieldType.ENUM, tuple(SCENARIO_KIND_PARTS))
# Every key that a scenario section may hold, whatever its kind.
SCENARIO_PARTS = (
    SCENARIO_KIND,
    *SCENARIO_SHARED_PARTS,
    *(part for parts in SCENARIO_KIND_PARTS.values() for part in parts),
)


def scenario_parts(kind: Any) -> tuple[Part, ...]:
    """The parts of a scenario of ``kind``: the kind, the shared parts, then its own parts.

    An unknown or absent kind has only the kind and the shared parts.
    """
    own = SCENARIO_KIND_PARTS.get(kind, ()) if isinstance(kind, str) else ()
    return (SCENARIO_KIND, *SCENARIO_SHARED_PARTS, *own)


REFERENCE_PLAN_PARTS = _dataclass_parts(ReferencePlan)
CAMPAIGN_PARTS = (_key("purpose", FieldType.INTEGER), _key("count", FieldType.INTEGER))
RATE_REQUIREMENTS = ("S1", "S2", "accuracy")
REQUIREMENT_PARTS = _dataclass_parts(EvaluationRules, without=frozenset({"s1", "s2", "accuracy"}))
RATE_PARTS = _dataclass_parts(RateRequirement)
NOMINAL = "nominal"
CONDITION_PARTS = (
    _key("name", FieldType.TEXT),
    _key("index", FieldType.INTEGER),
    _key("n_max", FieldType.INTEGER),
)
# Model keys that config._parse_condition reads for each condition kind.
CONDITION_MODEL_PARTS = MappingProxyType(
    {
        NOMINAL: (),
        "heavy_tail": (
            _key("event_probability", FieldType.NUMBER),
            _key("event_wind_mean_kt", FieldType.NUMBER),
            _key("event_wind_standard_deviation_kt", FieldType.NUMBER),
        ),
        "day_factor": (
            _key("day_factor_sigma", FieldType.NUMBER),
            _key("block_size", FieldType.INTEGER),
            _key("reference_block_size", FieldType.INTEGER),
        ),
    }
)
CONDITION_KIND = _key("kind", FieldType.ENUM, choices=tuple(CONDITION_MODEL_PARTS))


def condition_kinds(scenario_kind: Any) -> tuple[str, ...]:
    """Condition kinds that a scenario of ``scenario_kind`` accepts (config, 2026-10-30)."""
    if scenario_kind in NOMINAL_ONLY_SCENARIOS:
        return (NOMINAL,)
    return tuple(CONDITION_MODEL_PARTS)


def adverse_parts(conditions: Iterable[Any]) -> tuple[Part, ...]:
    """U03 parts: the assumption of each named condition of a kind other than nominal."""
    return tuple(
        Part(condition["name"], condition["name"], FieldType.TEXT)
        for condition in conditions
        if isinstance(condition, dict)
        and isinstance(condition.get("name"), str)
        and (condition.get("model") or {}).get("kind") != NOMINAL
    )


MISSING, INVALID = "missing", "invalid"


@dataclass(frozen=True)
class SettingGap:
    """A value of the execution configuration that is absent (``MISSING``) or has the
    wrong shape (``INVALID``), found before the configuration is parsed.

    ``section`` is the part of ``a3.execucao`` (``scenario``, ``conditions`` ...) or
    ``parameters`` for the method parameters of a sheet; ``key`` is the configuration key.
    ``group`` names the item of the section: the condition number (``"2"``), the
    requirement (``"S1"``) or the sheet label; ``None`` for a section without items.
    """

    section: str
    key: str
    problem: str
    group: str | None = None


@dataclass(frozen=True)
class Pending:
    """One pending of a check: the methodology item, a message and the v1.0 section.

    The message names the problem in plain words, without item codes; the item and the
    section go apart. ``field`` is the id of the schema field (or the section of the
    execution configuration) that the person fills to clear the pending (``A1.07`` for
    the Gate 1 item ``G1.08``); ``None`` when no single field holds it. ``gaps`` lists
    the absent or malformed configuration values, so an adapter can name each one.
    ``detail`` keeps the technical text of a refusal, apart from the message.
    """

    item: str
    message: str
    section: str
    field: str | None = None
    gaps: tuple[SettingGap, ...] = ()
    detail: str = ""


@dataclass(frozen=True)
class MissingValue:
    """A required value that a person has not filled yet: a field, a part or a reason."""

    field: str
    part: str | None = None  # key of the missing part; None for the whole value
    justification: bool = False


def missing_values(spec: FieldSpec, value: Any, justification: Any) -> tuple[MissingValue, ...]:
    """What a person still has to fill in a required field ``spec``.

    A mapping lists its missing required parts, or the whole value when it is absent; a
    mapping without required parts (a method with no parameter to fill) is never
    missing. A decision field also needs its justification.
    """
    found: list[MissingValue] = []
    if spec.field_type is FieldType.MAPPING:
        required = [part for part in spec.parts if part.required]
        if _is_missing(value) and required:
            found.append(MissingValue(spec.id))
        elif isinstance(value, dict):
            found += [
                MissingValue(spec.id, part.key)
                for part in required
                if _is_missing(value.get(part.key))
            ]
    elif _is_missing(value):
        found.append(MissingValue(spec.id))
    if spec.requires_justification and _is_missing(justification):
        found.append(MissingValue(spec.id, justification=True))
    return tuple(found)


def validate_value(
    spec: FieldSpec, value: Any, *, justification: Any = None
) -> tuple[Pending, ...]:
    """Pendings of one value against its field; a missing value is a pending, not an error."""
    if _is_missing(value):
        problems = [f"Falta preencher o campo {spec.label}."] if spec.required else []
    else:
        problems = [
            f"{spec.label}: {problem}"
            for problem in _problems(
                value,
                spec.field_type,
                choices=spec.choices,
                parts=spec.parts,
                item_type=spec.item_type,
            )
        ]
    if spec.requires_justification and _is_missing(justification):
        problems.append(f"Falta a justificativa do campo {spec.label}.")
    return tuple(Pending(spec.id, message, spec.section, spec.id) for message in problems)


def part_problems(part: Part, value: Any) -> list[str]:
    """Problems of one present value of ``part``: domain, type and list length."""
    problems = _problems(value, part.field_type, choices=part.choices, item_type=part.item_type)
    if not problems and part.length is not None and len(value) != part.length:
        problems.append(f"use {part.length} valores.")
    return problems


def is_missing(value: Any) -> bool:
    """An absent value: ``None`` or a blank text."""
    return _is_missing(value)


def _is_missing(value: Any) -> bool:
    return value is None or (isinstance(value, str) and not value.strip())


def _problems(
    value: Any,
    field_type: FieldType,
    *,
    choices: tuple[str, ...] = (),
    parts: tuple[Part, ...] = (),
    item_type: FieldType | None = None,
) -> list[str]:
    if field_type is FieldType.ENUM:
        if value in choices:
            return []
        return [f"valor fora do domínio: {value!r}. Use um destes: {', '.join(choices)}."]
    if field_type is FieldType.LIST and isinstance(value, list):
        return [
            f"item {index}: {problem}"
            for index, item in enumerate(value, start=1)
            for problem in _problems(item, item_type, choices=choices, parts=parts)
        ]
    if field_type is FieldType.MAPPING and isinstance(value, dict):
        return _mapping_problems(value, choices=choices, parts=parts, item_type=item_type)
    match field_type:
        case FieldType.TEXT:
            valid = isinstance(value, str)
        case FieldType.NUMBER:
            valid = isinstance(value, int | float) and not isinstance(value, bool)
            valid = valid and isfinite(value)
        case FieldType.INTEGER:
            valid = isinstance(value, int) and not isinstance(value, bool)
        case FieldType.BOOLEAN:
            valid = isinstance(value, bool)
        case _:
            valid = False  # a list or mapping field with a value of another shape
    return [] if valid else [f"tipo inválido: use um valor do tipo {field_type.value}."]


def _mapping_problems(
    value: dict, *, choices: tuple[str, ...], parts: tuple[Part, ...], item_type: FieldType | None
) -> list[str]:
    allowed = {part.key for part in parts} or set(choices)
    problems = [f"chave desconhecida: {key}." for key in value if allowed and key not in allowed]
    for part in parts:
        if _is_missing(value.get(part.key)):
            if part.required:
                problems.append(f"falta preencher {part.label}.")
        else:
            problems += [
                f"{part.label}: {problem}"
                for problem in _problems(
                    value[part.key], part.field_type, choices=part.choices, item_type=part.item_type
                )
            ]
    if item_type is not None:
        for key, item in value.items():
            if _is_missing(item):
                problems.append(f"falta preencher {key}.")
            else:
                problems += [f"{key}: {problem}" for problem in _problems(item, item_type)]
    return problems


_a1 = partial(FieldSpec, artifact=Artifact.A1, gate=1, section="§7.1")
_a2 = partial(FieldSpec, artifact=Artifact.A2, gate=2, section="§7.2")
_a3 = partial(FieldSpec, artifact=Artifact.A3, gate=3, section="§7.3")

# Perfil da campanha: the nine fields of v1.0 §7.1, in the order of the form.
A1_FIELDS: tuple[FieldSpec, ...] = (
    _a1(
        id="A1.01",
        key="supported_decision",
        label="Decisão apoiada",
        help="Diga qual decisão externa a estimativa apoia. Se ela não existe, declare a "
        "ausência. Não invente uma decisão.",
        item_class=ItemClass.FREE_TEXT,
        field_type=FieldType.TEXT,
        example="Nenhuma decisão operacional aeronáutica foi definida. A campanha investiga "
        "quando encerrar a estimação com qualidade suficiente e menor custo.",
    ),
    _a1(
        id="A1.02",
        key="estimand",
        label="Estimando",
        help="Diga a quantidade estimada. Outra quantidade além da média exige preencher os "
        "pontos de extensão (v1.0 §4).",
        item_class=ItemClass.DECISION,
        field_type=FieldType.TEXT,
        example="Esperança de fuel_consumed na rota de 150 NM, sob a distribuição das "
        "entradas da condição nominal.",
    ),
    _a1(
        id="A1.03",
        key="sampling_unit",
        label="Unidade amostral",
        help="Diga o que conta como uma observação, isto é, como as observações nascem dentro "
        "da campanha.",
        item_class=ItemClass.DECISION,
        field_type=FieldType.TEXT,
        example="Uma execução identificada do cenário, com as entradas e a semente dela.",
    ),
    _a1(
        id="A1.04",
        key="evaluated_condition",
        label="Condição da campanha",
        help="Descreva cenário, entradas, amostragem e perturbações do modelo. Escolha o modo: "
        "parada operacional (operational_stop) ou replay. Orçamento, lote e checkpoints "
        "ficam no A1.07.",
        item_class=ItemClass.DECISION,
        field_type=FieldType.MAPPING,
        section="§7.1, §5.1",
        parts=(
            Part("scenario", "Cenário", FieldType.TEXT),
            Part("inputs", "Entradas", FieldType.TEXT),
            Part("sampling", "Amostragem", FieldType.TEXT),
            Part("nominal_condition", "Condição nominal", FieldType.TEXT),
            Part("mode", "Modo", FieldType.ENUM, EVALUATION_MODES),
        ),
        example={
            "scenario": "synthetic-route-model-v1",
            "inputs": "Altitude uniforme entre 10.000 e 35.000 ft; velocidade uniforme entre "
            "350 e 550 kt; rota fixa de 150 NM.",
            "sampling": "Monte Carlo (mc).",
            "nominal_condition": "Vento normal com média 0 kt e desvio-padrão 20 kt; ruído "
            "lognormal com sigma 0,03; piso de 50 kt na velocidade de solo.",
            "mode": "operational_stop",
        },
    ),
    _a1(
        id="A1.05",
        key="quality_target",
        label="Meta de qualidade",
        help="Diga a precisão pedida à estimativa: precisão absoluta ou relativa, cobertura, "
        "erro ou risco.",
        item_class=ItemClass.DECISION,
        field_type=FieldType.TEXT,
        example="Semi-largura relativa alvo de 2% e nível nominal de 95%.",
    ),
    _a1(
        id="A1.06",
        key="stop_consequences",
        label="Consequências da parada",
        help="Diga o que se perde ao parar cedo demais e ao parar tarde demais. Os requisitos "
        "de adequação cobrem a primeira perda, e o custo cobre a segunda.",
        item_class=ItemClass.FREE_TEXT,
        field_type=FieldType.TEXT,
        example="Parar cedo dá uma estimativa imprecisa ou um intervalo pouco confiável. "
        "Parar tarde gasta execuções além do necessário.",
    ),
    _a1(
        id="A1.07",
        key="budget",
        label="Orçamento",
        help="Dê o tamanho mínimo (n_min), o teto de execuções (n_max), o tamanho do lote "
        "(batch_size), os checkpoints elegíveis e a unidade de custo. O custo realizado ou "
        "virtual vem do modo (A1.04).",
        item_class=ItemClass.DECISION,
        field_type=FieldType.MAPPING,
        parts=(
            Part(
                "n_min",
                "Tamanho mínimo",
                FieldType.INTEGER,
                help="Número de execuções antes do primeiro checkpoint em que o critério pode "
                "parar (n_min). Exemplo: 50.",
            ),
            Part(
                "n_max",
                "Teto de execuções",
                FieldType.INTEGER,
                help="Número máximo de execuções da campanha (n_max). Ao chegar nele sem parar "
                "pela própria regra, a campanha recebe n_max_reached. Exemplo: 300.",
            ),
            Part(
                "batch_size",
                "Tamanho do lote",
                FieldType.INTEGER,
                help="Execuções acumuladas entre dois checkpoints (batch_size). Exemplo: 5.",
            ),
            Part(
                "checkpoints",
                "Checkpoints elegíveis",
                FieldType.TEXT,
                help="Os pontos em que o critério de parada decide se a campanha continua ou "
                "termina. Exemplo: a cada lote, a partir do tamanho mínimo: 50, 55, …, 300.",
            ),
            Part(
                "cost_unit",
                "Unidade de custo",
                FieldType.TEXT,
                help="O que conta como custo da campanha. Exemplo: execuções do cenário "
                "realizadas, inclusive as auxiliares.",
            ),
        ),
        example={
            "n_min": 50,
            "n_max": 300,
            "batch_size": 5,
            "checkpoints": "A cada lote, a partir do tamanho mínimo: 50, 55, …, 300.",
            "cost_unit": "Execuções do cenário realizadas na campanha, inclusive as auxiliares.",
        },
    ),
    _a1(
        id="A1.08",
        key="cap_and_fallback",
        label="Teto",
        help="Diga o que acontece quando o critério não para até o teto n_max. Parar pela "
        "própria regra não é o mesmo que ser adequado.",
        item_class=ItemClass.DECISION,
        field_type=FieldType.TEXT,
        example="Avaliar o critério antes do teto, inclusive em 300. Sem atendimento, "
        "registrar n_max_reached e preservar a estimativa e o intervalo observado.",
    ),
    _a1(
        id="A1.09",
        key="domain_limits",
        label="Limites de domínio",
        help="Diga as condições em que a conclusão não vale sem avaliação própria.",
        item_class=ItemClass.FREE_TEXT,
        field_type=FieldType.TEXT,
        example="Não generalizar para outros cenários, desenhos amostrais, lotes ou para o ASA "
        "e a AsaPy sem avaliação própria.",
    ),
)

# Ficha do método (v1.0 §7.2): six core fields, then four descriptive ones. Examples: the
# C03 (chow_robbins) sheet of the fuel scenario.
CARD_FIELDS: tuple[FieldSpec, ...] = (
    _a2(
        id="A2.01",
        key="identifier",
        label="Identificação",
        help="Escolha o método implementado no HaltSim e dê um rótulo curto. Diga a fonte na "
        "justificativa. A versão (SHA-256 do módulo e revisão do commit) vem no congelamento.",
        item_class=ItemClass.DECISION,
        field_type=FieldType.MAPPING,
        parts=(
            Part("name", "Método", FieldType.ENUM, tuple(PROCEDURES)),
            Part("label", "Rótulo", FieldType.TEXT),
        ),
        example={"name": "chow_robbins", "label": "C03"},
    ),
    _a2(
        id="A2.02",
        key="role",
        label="Papel do método",
        help="Escolha o papel: candidato, referência de orçamento fixo ou comparador de "
        "diagnóstico. O papel não recomenda o método: a recomendação fica na declaração de "
        "adequação.",
        item_class=ItemClass.DECISION,
        field_type=FieldType.ENUM,
        choices=tuple(sorted(METHOD_ROLES)),
        example="candidate",
    ),
    _a2(
        id="A2.03",
        key="terminal_objective",
        label="Objetivo terminal",
        help="Diga a condição que o método tenta reconhecer: precisão absoluta ou relativa, "
        "estabilidade, consumo de orçamento ou outro objetivo suportado.",
        item_class=ItemClass.DECISION,
        field_type=FieldType.TEXT,
        example="Precisão absoluta da média: semi-largura alvo d.",
    ),
    _a2(
        id="A2.04",
        key="parameters",
        label="Parâmetros",
        help="Dê os parâmetros do procedimento, com unidades. Justifique os valores antes da "
        "rodada. A semi-largura alvo d e o orçamento do Fixed vêm da condição.",
        item_class=ItemClass.DECISION,
        field_type=FieldType.MAPPING,
        example={"pilot_size": 50, "confidence_level": 0.95},
    ),
    _a2(
        id="A2.05",
        key="compatibility",
        label="Compatibilidade preliminar",
        help="Escolha compatível, incerta ou incompatível com o perfil, e justifique. Se for "
        "incerta, registre na justificativa a hipótese que o contrato avalia. Um método "
        "incompatível com o perfil não roda e fica entre os métodos excluídos.",
        item_class=ItemClass.DECISION,
        field_type=FieldType.ENUM,
        section="§7.2, §8",
        choices=COMPATIBILITY_VALUES,
        example="incerta",
    ),
    _a2(
        id="A2.06",
        key="eligible_for_a5",
        label="Elegibilidade para a declaração de adequação",
        help="Diga se o método recebe declaração de adequação. Na justificativa, diga o "
        "objetivo avaliado.",
        item_class=ItemClass.DECISION,
        field_type=FieldType.BOOLEAN,
        section="§7.2, §8",
        example=True,
    ),
    _a2(
        id="A2.07",
        key="family",
        label="Família",
        help="Diga a família metodológica. O valor é uma coluna informativa no registro de "
        "resultados.",
        item_class=ItemClass.FREE_TEXT,
        field_type=FieldType.TEXT,
        example="absolute",
    ),
    _a2(
        id="A2.08",
        key="assumptions",
        label="Pressupostos",
        help="Diga que dados o método supõe: as condições necessárias ou plausíveis.",
        item_class=ItemClass.FREE_TEXT,
        field_type=FieldType.TEXT,
        example="Execuções iid, variância não degenerada e quarto momento finito.",
    ),
    _a2(
        id="A2.09",
        key="declared_guarantee",
        label="Garantia declarada",
        help="Diga se a garantia é teórica, assintótica, empírica ou nenhuma.",
        item_class=ItemClass.FREE_TEXT,
        field_type=FieldType.TEXT,
        example="Assintótica: limite do tempo de parada. A fonte não demonstra cobertura no "
        "índice aleatório.",
    ),
    _a2(
        id="A2.10",
        key="known_risks",
        label="Riscos conhecidos",
        help="Diga riscos como parada prematura, instabilidade, valor zero ou dependência. Se "
        "as fontes não declaram riscos, escreva que não declaram.",
        item_class=ItemClass.FREE_TEXT,
        field_type=FieldType.TEXT,
        example="Exatidão abaixo do nível nominal fora da hipótese iid e sob cauda pesada.",
    ),
)

# A3 items that the execution configuration does not keep (specification 2026-10-21, §3.3).
PROTOCOL_FIELDS: tuple[FieldSpec, ...] = (
    _a3(
        id="U01",
        key="reference_sufficiency",
        label="Referência e suficiência: critério de suficiência e limites",
        help="Diga o critério de suficiência da referência r e os limites dela. O valor de r "
        "e o plano da referência ficam na configuração de execução.",
        item_class=ItemClass.DECISION,
        field_type=FieldType.TEXT,
        section="§7.3, §10",
        example="Uma referência MC independente por condição, com semi-largura relativa alvo "
        "de 0,1% a 99%. Se o alvo falhar, estender pela mesma regra até atingi-lo.",
    ),
    _a3(
        id="U03",
        key="adverse_assumptions",
        label="Condições adversas: pressuposto testado por condição",
        help="Para cada condição adversa, diga o pressuposto que ela testa. Defina antes da "
        "rodada. O modelo e a intensidade ficam na configuração de execução.",
        item_class=ItemClass.DECISION,
        field_type=FieldType.MAPPING,
        item_type=FieldType.TEXT,
        example={"heavy_tail": "Normalidade.", "dependence": "Independência."},
    ),
    _a3(
        id="U08",
        key="used_seed_purposes",
        label="Sementes: propósitos de semente já usados",
        help="Liste os propósitos de semente das rodadas anteriores. A campanha principal usa "
        "um ramo novo e não reutiliza os planos dos pilotos.",
        item_class=ItemClass.DECISION,
        field_type=FieldType.LIST,
        item_type=FieldType.INTEGER,
        example=[0, 1, 2, 4],
    ),
    _a3(
        id="U09",
        key="numeric_tolerances",
        label="Verificações técnicas: tolerâncias numéricas",
        help="Dê rtol e atol da comparação de repetição. Entradas, ids, chaves de fluxo, "
        "contagens e estados têm comparação exata.",
        item_class=ItemClass.DECISION,
        field_type=FieldType.MAPPING,
        section="§7.3, §11",
        parts=(Part("rtol", "rtol", FieldType.NUMBER), Part("atol", "atol", FieldType.NUMBER)),
        example={"rtol": 1e-12, "atol": 1e-10},
    ),
    _a3(
        id="U11",
        key="selection",
        label="Preferências: seleção condicional e δ",
        help="Diga a regra de seleção entre os adequados e a diferença material δ. Fixe os "
        "dois antes da rodada.",
        item_class=ItemClass.DECISION,
        field_type=FieldType.MAPPING,
        section="§7.3, §7.5",
        parts=(
            Part("rule", "Regra de seleção", FieldType.TEXT),
            Part("delta", "δ", FieldType.NUMBER),
        ),
        example={
            "rule": "Por condição, vence o candidato adequado com menor custo médio. Custo "
            "médio idêntico é empate, e todos os empatados vencem.",
            "delta": 0,
        },
    ),
    _a3(
        id="U17",
        key="failures_and_exclusions",
        label="Falhas e exclusões",
        help="Diga como tratar execuções ausentes, inválidas e duplicadas, exceções, novas "
        "tentativas, source_exhausted, failed e n_max_reached.",
        item_class=ItemClass.DECISION,
        field_type=FieldType.TEXT,
        example="Sem nova tentativa automática. Uma falha técnica preserva a evidência e "
        "interrompe a rodada para diagnóstico. n_max_reached e budget_insufficient entram nas "
        "taxas e contam como não conclusão. source_exhausted e failed são falhas técnicas.",
    ),
    _a3(
        id="U18",
        key="outliers",
        label="Outliers",
        help="Diga a regra de outliers, fixada antes, e como os excluídos ficam preservados.",
        item_class=ItemClass.DECISION,
        field_type=FieldType.TEXT,
        example="Nenhuma exclusão de outliers.",
    ),
    _a3(
        id="U24",
        key="transfer_limits",
        label="Limites de transferência",
        help="Diga as condições em que a conclusão não vale. Parta do A1.09.",
        item_class=ItemClass.FREE_TEXT,
        field_type=FieldType.TEXT,
        example="Cenário sintético; o consumo é métrica do ambiente sintético. Não vale para o "
        "ASA e a AsaPy originais, outros modelos, outras intensidades das condições adversas, "
        "outros lotes ou outro n_max.",
    ),
    _a3(
        id="U26",
        key="prior_expectations",
        label="Expectativas prévias",
        help="Para cada candidato elegível (rótulo) e cada condição, diga o resultado esperado "
        "e o motivo. Registre antes da rodada. Errar uma expectativa não é falha.",
        item_class=ItemClass.FREE_TEXT,
        field_type=FieldType.MAPPING,
        item_type=FieldType.MAPPING,
        example={
            "C03": {
                "nominal": "Adequado, com ressalva de tolerância (exatidão ~94%).",
                "heavy_tail": "Exatidão abaixo do nível nominal: adequado, com ressalva de "
                "tolerância, ou inadequado.",
                "dependence": "Inadequado (exatidão ~72%).",
            }
        },
    ),
    _a3(
        id="U27",
        key="amendments",
        label="Emendas",
        help="Registre cada mudança feita depois de um piloto ou do congelamento: data, "
        "mudança, motivo e decisão.",
        item_class=ItemClass.FREE_TEXT,
        field_type=FieldType.LIST,
        item_type=FieldType.MAPPING,
        parts=(
            Part("date", "Data", FieldType.TEXT),
            Part("change", "Mudança", FieldType.TEXT),
            Part("reason", "Motivo", FieldType.TEXT),
            Part("decision", "Decisão", FieldType.TEXT),
        ),
        example=[
            {
                "date": "2026-10-25",
                "change": "Troca de termos para a linguagem ubíqua do glossário.",
                "reason": "Um termo por conceito. Regras, parâmetros e resultados não mudam.",
                "decision": "docs/decisions/2026-10-25-linguagem-ubiqua.md",
            }
        ],
    ),
    _a3(
        id="U28",
        key="sensitivity_and_favoritism",
        label="Sensibilidade e favorecimento",
        help="Dê o plano de sensibilidade ou declare a limitação. Responda à checagem: "
        "condições escolhidas sem rodar critérios; um pressuposto por condição adversa; "
        "comparador da prática atual fixado antes.",
        item_class=ItemClass.DECISION,
        field_type=FieldType.TEXT,
        example="Checagem documental: (1) condições escolhidas sem rodar critérios; (2) um "
        "pressuposto por condição adversa; (3) comparador da prática atual fixado antes. "
        "Sensibilidade à intensidade: limitação declarada.",
    ),
)


class Source(StrEnum):
    CARD = "ficha do método (A2)"
    EXECUTION = "configuração de execução"
    CODE_RULE = "regra determinística no código"
    PROTOCOL = "contrato (A3)"
    FREEZE = "automático no congelamento"


@dataclass(frozen=True)
class ItemSource:
    """Where an A3 item lives: card keys, config paths, modules, protocol key or output."""

    kind: Source
    where: tuple[str, ...]


@dataclass(frozen=True)
class UItem:
    id: str
    label: str
    sources: tuple[ItemSource, ...]
    section: str = "§7.3"


def _src(kind: Source, *where: str) -> ItemSource:
    return ItemSource(kind, where)


# Sources: specification 2026-10-21, §3.3. U17 also has a protocol entry (task 02).
U_ITEMS: tuple[UItem, ...] = (
    UItem(
        "U01",
        "Referência e suficiência",
        (
            _src(Source.EXECUTION, "conditions[].reference", "reference_plan"),
            _src(Source.PROTOCOL, "reference_sufficiency"),
        ),
        "§7.3, §10",
    ),
    UItem("U02", "Condição nominal", (_src(Source.EXECUTION, "scenario", "conditions[].model"),)),
    UItem(
        "U03",
        "Condições adversas",
        (
            _src(Source.EXECUTION, "conditions[].model", "conditions[].n_max"),
            _src(Source.PROTOCOL, "adverse_assumptions"),
        ),
    ),
    UItem("U04", "Candidatos elegíveis", (_src(Source.CARD, "eligible_for_a5", "compatibility"),)),
    UItem("U05", "Papéis neutros", (_src(Source.CARD, "role"),)),
    UItem("U06", "Parâmetros dos critérios", (_src(Source.CARD, "parameters"),)),
    UItem("U07", "Lote e checkpoints", (_src(Source.CARD, "parameters"),)),
    UItem(
        "U08",
        "Sementes",
        (
            _src(Source.EXECUTION, "master_seed", "campaigns.purpose", "reference_plan"),
            _src(Source.PROTOCOL, "used_seed_purposes"),
        ),
    ),
    UItem(
        "U09",
        "Verificações técnicas",
        (
            _src(Source.CODE_RULE, "sandbox_aero.study.paired_campaign"),
            _src(Source.PROTOCOL, "numeric_tolerances"),
        ),
    ),
    UItem("U10", "Requisitos de adequação", (_src(Source.EXECUTION, "requirements"),)),
    UItem("U11", "Preferências", (_src(Source.PROTOCOL, "selection"),)),
    UItem(
        "U13",
        "Precisão Monte Carlo",
        (_src(Source.CODE_RULE, "sandbox_aero.study.monte_carlo_precision"),),
        "§7.3, §10",
    ),
    UItem("U14", "Número de campanhas", (_src(Source.EXECUTION, "campaigns.count"),), "§7.3, §10"),
    UItem(
        "U15",
        "Modo de avaliação",
        (_src(Source.CODE_RULE, "sandbox_aero.study.paired_campaign"),),
        "§7.3, §9",
    ),
    UItem(
        "U16",
        "Semântica de custo",
        (_src(Source.CODE_RULE, "sandbox_aero.reporting.campaign_results"),),
        "§7.3, §7.4",
    ),
    UItem(
        "U17",
        "Falhas e exclusões",
        (
            _src(
                Source.CODE_RULE,
                "sandbox_aero.study.campaign_events",
                "sandbox_aero.study.campaign_run",
            ),
            _src(Source.PROTOCOL, "failures_and_exclusions"),
        ),
    ),
    UItem("U18", "Outliers", (_src(Source.PROTOCOL, "outliers"),)),
    UItem(
        "U19",
        "Semântica terminal",
        (_src(Source.CODE_RULE, "sandbox_aero.experiments.campaign_runner"),),
    ),
    UItem(
        "U20",
        "Estados da declaração",
        (_src(Source.CODE_RULE, "sandbox_aero.study.adequacy"),),
        "§7.3, §7.5",
    ),
    UItem(
        "U21",
        "Proveniência",
        (_src(Source.FREEZE, "manifest.json: configuração, versões, hashes e ambiente"),),
        "§7.3, §11",
    ),
    UItem(
        "U22",
        "Commit limpo",
        (_src(Source.FREEZE, "manifest.json: revisão e estado da árvore Git"),),
        "§7.3, §11",
    ),
    UItem(
        "U23",
        "Pacote de reprodução",
        (_src(Source.FREEZE, "manifest.json: checksums dos arquivos congelados"),),
        "§7.3, §11",
    ),
    UItem("U24", "Limites de transferência", (_src(Source.PROTOCOL, "transfer_limits"),)),
    UItem(
        "U25",
        "Versão congelada do contrato",
        (
            _src(Source.EXECUTION, "protocol_version"),
            _src(Source.FREEZE, "manifest.json: SHA-256 do A3"),
        ),
    ),
    UItem("U26", "Expectativas prévias", (_src(Source.PROTOCOL, "prior_expectations"),)),
    UItem("U27", "Emendas", (_src(Source.PROTOCOL, "amendments"),)),
    UItem(
        "U28",
        "Sensibilidade e favorecimento",
        (_src(Source.PROTOCOL, "sensitivity_and_favoritism"),),
    ),
)
