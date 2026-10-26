"""Field schema of the methodology artifacts A1, A2 and A3 (v0.3 §5.1–§5.3).

One ``FieldSpec`` per methodology item is the single source for validation, forms and
Markdown export. Classes follow the revised item classification of 2026-10-25; the ten
"to confirm" items follow the prototype specification of 2026-10-21, §4.2 (decision D3).
Pure data and pure functions: no user interface, no files.
"""

from collections.abc import Iterable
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
    PROCEDURES,
    EvaluationRules,
    ReferencePlan,
    derived_parameters,
)
from sandbox_aero.study.requirement_rules import RateRequirement

EVALUATION_MODES = tuple(COST_STATUS_BY_MODE)  # operational_stop, replay (v0.3 §4.4)
COMPATIBILITY_VALUES = ("compativel", "incerta", "incompativel_com_perfil")
EXECUTION_STRUCTURES = ("independencia", "dependencia", "estratificacao", "desconhecida")
EXTENSIONS = MappingProxyType(
    {
        "post_stop_retreat": "recuo pós-parada (§7)",
        "batch_sensitivity": "diagnóstico D: sensibilidade a lote",
        "false_plateau": "diagnóstico D: falso platô",
        "local_stability": "diagnóstico D: estabilidade local",
        "savings": "métrica P: economia",
        "final_size_dispersion": "métrica P: dispersão do tamanho final",
        "overshoot": "métrica P: overshoot",
        "wall_clock": "métrica P: wall-clock",
        "external_application": "aplicação externa (Etapa 6)",
        "independent_reproduction": "reprodução independente (§10.4)",
    }
)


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
    """Fixed key of a composite value (for example, the mode inside A1.06)."""

    key: str
    label: str
    field_type: FieldType
    choices: tuple[str, ...] = ()
    item_type: FieldType | None = None  # type of the items of a list part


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
    core: bool = True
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
        return self.core and self.item_class in HUMAN_CLASSES


PARAMETER_TYPES = MappingProxyType({int: FieldType.INTEGER, float: FieldType.NUMBER})


def parameter_parts(method: str) -> tuple[Part, ...]:
    """Editable parameters of a method (A2.08): its procedure config fields, minus the
    parameters that the core derives per condition (``config.derived_parameters``)."""
    config_class, _ = PROCEDURES[method]
    return _dataclass_parts(config_class, without=derived_parameters(method))


def _dataclass_parts(
    config_class: type, *, without: frozenset[str] = frozenset()
) -> tuple[Part, ...]:
    """Numeric fields of a configuration dataclass; the label is the configuration key."""
    types = get_type_hints(config_class)
    return tuple(
        Part(field.name, field.name, PARAMETER_TYPES[types[field.name]])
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
SCENARIO_PARTS = (
    _key("label", FieldType.TEXT),
    _key("route_distance_nm", FieldType.NUMBER),
    _key("altitude_range_ft", FieldType.LIST, item_type=FieldType.NUMBER),
    _key("speed_range_kt", FieldType.LIST, item_type=FieldType.NUMBER),
    _key("sampling_method", FieldType.ENUM, choices=tuple(sorted(SAMPLING_METHODS))),
    _key("wind_mean_kt", FieldType.NUMBER),
    _key("wind_standard_deviation_kt", FieldType.NUMBER),
    _key("noise_sigma", FieldType.NUMBER),
)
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
# U12 parts: the reason of each unused extension.
EXTENSION_PARTS = tuple(Part(key, label, FieldType.TEXT) for key, label in EXTENSIONS.items())


def adverse_parts(conditions: Iterable[Any]) -> tuple[Part, ...]:
    """U03 parts: the assumption of each named condition of a kind other than nominal."""
    return tuple(
        Part(condition["name"], condition["name"], FieldType.TEXT)
        for condition in conditions
        if isinstance(condition, dict)
        and isinstance(condition.get("name"), str)
        and (condition.get("model") or {}).get("kind") != NOMINAL
    )


@dataclass(frozen=True)
class Pending:
    item: str
    message: str
    section: str


def validate_value(
    spec: FieldSpec, value: Any, *, justification: Any = None
) -> tuple[Pending, ...]:
    """Pendings of one value against its field; a missing value is a pending, not an error."""
    if _is_missing(value):
        problems = [f"Falta preencher: {spec.label}."] if spec.required else []
    else:
        problems = _problems(
            value, spec.field_type, choices=spec.choices, parts=spec.parts, item_type=spec.item_type
        )
    if spec.requires_justification and _is_missing(justification):
        problems.append(f"Falta a justificativa da decisão: {spec.label}.")
    return tuple(Pending(spec.id, message, spec.section) for message in problems)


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
        return [f"Valor fora do domínio: {value!r}. Use um destes: {', '.join(choices)}."]
    if field_type is FieldType.LIST and isinstance(value, list):
        return [
            f"Item {index}: {problem}"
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
    return [] if valid else [f"Tipo inválido: use um valor do tipo {field_type.value}."]


def _mapping_problems(
    value: dict, *, choices: tuple[str, ...], parts: tuple[Part, ...], item_type: FieldType | None
) -> list[str]:
    allowed = {part.key for part in parts} or set(choices)
    problems = [f"Chave desconhecida: {key}." for key in value if allowed and key not in allowed]
    for part in parts:
        if _is_missing(value.get(part.key)):
            problems.append(f"Falta preencher: {part.label}.")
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
                problems.append(f"Falta preencher: {key}.")
            else:
                problems += [f"{key}: {problem}" for problem in _problems(item, item_type)]
    return problems


_a1 = partial(FieldSpec, artifact=Artifact.A1, gate=1, section="§5.1")
_a2 = partial(FieldSpec, artifact=Artifact.A2, gate=2, section="§5.2")
_a3 = partial(FieldSpec, artifact=Artifact.A3, gate=3, section="§5.3")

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
        help="Diga a quantidade estimada: a média ou outra quantidade suportada.",
        item_class=ItemClass.DECISION,
        field_type=FieldType.TEXT,
        example="Esperança de fuel_consumed na rota de 150 NM, sob a distribuição das "
        "entradas da condição nominal.",
    ),
    _a1(
        id="A1.03",
        key="response",
        label="Resposta",
        help="Diga nome, unidade, domínio e sinal esperado. Nome e unidade vêm do cenário.",
        item_class=ItemClass.DECISION,
        field_type=FieldType.TEXT,
        example="fuel_consumed; unidade sintética; escalar positivo.",
    ),
    _a1(
        id="A1.04",
        key="sampling_unit",
        label="Unidade amostral",
        help="Diga o que constitui uma execução independente.",
        item_class=ItemClass.DECISION,
        field_type=FieldType.TEXT,
        example="Uma execução identificada do cenário, com as entradas e a seed dela.",
    ),
    _a1(
        id="A1.05",
        key="execution_structure",
        label="Estrutura das execuções",
        help="Escolha independência, dependência, estratificação ou desconhecida.",
        item_class=ItemClass.DECISION,
        field_type=FieldType.ENUM,
        choices=EXECUTION_STRUCTURES,
        example="independencia",
    ),
    _a1(
        id="A1.06",
        key="evaluated_condition",
        label="Condição avaliada",
        help="Descreva cenário, entradas, amostragem e condição nominal. Escolha o modo: "
        "parada operacional (operational_stop) ou replay. Orçamento, lote e checkpoints "
        "ficam no A1.11.",
        item_class=ItemClass.DECISION,
        field_type=FieldType.MAPPING,
        section="§5.1, §2.3",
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
        id="A1.07",
        key="quality_target",
        label="Meta de qualidade",
        help="Diga o que a estimativa precisa atingir: precisão absoluta ou relativa, "
        "cobertura, erro ou risco.",
        item_class=ItemClass.DECISION,
        field_type=FieldType.TEXT,
        example="Semi-largura relativa alvo de 2% e nível nominal de 95%.",
    ),
    _a1(
        id="A1.08",
        key="cost_unit",
        label="Custo",
        help="Diga a unidade de custo por execução. O custo realizado ou virtual vem do modo "
        "(A1.06).",
        item_class=ItemClass.DECISION,
        field_type=FieldType.TEXT,
        example="Execuções do cenário realizadas na campanha, inclusive as auxiliares.",
    ),
    _a1(
        id="A1.09",
        key="early_stop_consequence",
        label="Consequência da parada precoce",
        help="Diga o efeito de parar com informação insuficiente.",
        item_class=ItemClass.FREE_TEXT,
        field_type=FieldType.TEXT,
        example="Estimativa imprecisa ou intervalo com confiabilidade insuficiente.",
    ),
    _a1(
        id="A1.10",
        key="late_stop_consequence",
        label="Consequência da parada tardia",
        help="Diga o efeito do custo excessivo.",
        item_class=ItemClass.FREE_TEXT,
        field_type=FieldType.TEXT,
        example="Consome execuções além das necessárias para o requisito definido.",
    ),
    _a1(
        id="A1.11",
        key="budget",
        label="Orçamento",
        help="Dê n_min, n_max, o tamanho do lote e os checkpoints.",
        item_class=ItemClass.DECISION,
        field_type=FieldType.MAPPING,
        parts=(
            Part("n_min", "n_min", FieldType.INTEGER),
            Part("n_max", "n_max", FieldType.INTEGER),
            Part("batch_size", "Tamanho do lote", FieldType.INTEGER),
            Part("checkpoints", "Checkpoints", FieldType.TEXT),
        ),
        example={
            "n_min": 50,
            "n_max": 300,
            "batch_size": 5,
            "checkpoints": "A cada lote, a partir de n_min: 50, 55, …, 300.",
        },
    ),
    _a1(
        id="A1.12",
        key="cap_and_fallback",
        label="Cap e fallback",
        help="Diga a conduta quando a meta não é atendida até o teto n_max.",
        item_class=ItemClass.DECISION,
        field_type=FieldType.TEXT,
        example="Avaliar o critério antes do teto, inclusive em 300. Sem atendimento, "
        "registrar n_max_reached e preservar a estimativa e o intervalo observado.",
    ),
    _a1(
        id="A1.13",
        key="domain_limits",
        label="Limites de domínio",
        help="Diga as condições em que a conclusão não deve ser transferida.",
        item_class=ItemClass.FREE_TEXT,
        field_type=FieldType.TEXT,
        example="Não generalizar para outros cenários, desenhos amostrais, lotes ou ASA/AsaPy "
        "sem avaliação própria.",
    ),
)

# Examples: card C03 (chow_robbins) of the scenario 01.
CARD_FIELDS: tuple[FieldSpec, ...] = (
    _a2(
        id="A2.01",
        key="identifier",
        label="Identificador",
        help="Escolha o método implementado no HaltSim e dê um rótulo curto. A versão "
        "(SHA-256 do módulo e revisão do commit) vem no congelamento.",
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
        key="family",
        label="Família",
        help="Diga a família metodológica. O valor é uma coluna informativa no A4.",
        item_class=ItemClass.FREE_TEXT,
        field_type=FieldType.TEXT,
        example="absolute",
    ),
    _a2(
        id="A2.03",
        key="role",
        label="Papel neutro (method_role)",
        help="Escolha o papel experimental. O papel não recomenda o método: a recomendação "
        "fica no A5.",
        item_class=ItemClass.DECISION,
        field_type=FieldType.ENUM,
        section="§5.2, §4.1",
        choices=tuple(sorted(METHOD_ROLES)),
        example="candidate",
    ),
    _a2(
        id="A2.04",
        key="terminal_objective",
        label="Objetivo terminal",
        help="Diga a condição que o método tenta reconhecer: precisão absoluta ou relativa, "
        "estabilidade, consumo de orçamento ou outro objetivo suportado.",
        item_class=ItemClass.DECISION,
        field_type=FieldType.TEXT,
        section="§5.2, §4.2",
        example="Precisão absoluta da média: semi-largura alvo d.",
    ),
    _a2(
        id="A2.05",
        key="output_class",
        label="Classe de saída",
        help="Vem da interface do procedimento (ProcedureOutcome): estimativa com intervalo "
        "opcional. Escreva só se o método fugir disso.",
        item_class=ItemClass.DERIVED,
        field_type=FieldType.TEXT,
        overridable=True,
        example="Estimativa pontual e intervalo nativo (média ± d), só ao concluir.",
    ),
    _a2(
        id="A2.06",
        key="observed_evidence",
        label="Evidência observada",
        help="Diga as estatísticas que o método usa em cada checkpoint.",
        item_class=ItemClass.FREE_TEXT,
        field_type=FieldType.TEXT,
        example="Variância amostral com regularizador 1/n, testada a cada execução.",
    ),
    _a2(
        id="A2.07",
        key="assumptions",
        label="Pressupostos",
        help="Diga as condições necessárias ou plausíveis.",
        item_class=ItemClass.FREE_TEXT,
        field_type=FieldType.TEXT,
        example="Execuções iid, variância não degenerada e quarto momento finito.",
    ),
    _a2(
        id="A2.08",
        key="parameters",
        label="Parâmetros",
        help="Dê os parâmetros do procedimento, com unidades. Justifique os valores antes da "
        "rodada. A semi-largura alvo d e o orçamento do orçamento fixo vêm da condição.",
        item_class=ItemClass.DECISION,
        field_type=FieldType.MAPPING,
        example={"pilot_size": 50, "confidence_level": 0.95},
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
        key="available_evidence",
        label="Evidência disponível",
        help="Diga a evidência de amostra finita, de robustez, de implementação e de "
        "transferência.",
        item_class=ItemClass.FREE_TEXT,
        field_type=FieldType.TEXT,
        example="Simulações publicadas com distribuições não normais; regra descrita, sem "
        "código nem seeds.",
    ),
    _a2(
        id="A2.11",
        key="supported_modes",
        label="Modo suportado",
        help="Escolha parada operacional, replay ou os dois. Para replay, justifique que o "
        "critério é tempo de parada e não altera a trajetória. O study-campaign só executa "
        "parada operacional.",
        item_class=ItemClass.DECISION,
        field_type=FieldType.LIST,
        item_type=FieldType.ENUM,
        section="§5.2, §4.4",
        choices=EVALUATION_MODES,
        example=["operational_stop"],
    ),
    _a2(
        id="A2.12",
        key="batch_dependence",
        label="Dependência de lote",
        help="Diga como o lote e os checkpoints afetam a regra.",
        item_class=ItemClass.FREE_TEXT,
        field_type=FieldType.TEXT,
        example="Estágio inicial de 50 execuções, depois aquisição unitária. A regra não usa "
        "o lote da campanha.",
    ),
    _a2(
        id="A2.13",
        key="cap_and_fallback",
        label="Cap e fallback",
        help="Copia o cap e fallback do A1 (A1.12) e a semântica terminal (U19). Escreva só "
        "se o método diferir.",
        item_class=ItemClass.DERIVED,
        field_type=FieldType.TEXT,
        overridable=True,
        example="Avaliar o critério antes do teto. Sem atendimento até n_max, registrar "
        "n_max_reached.",
    ),
    _a2(
        id="A2.14",
        key="related_baseline",
        label="Baseline relacionado",
        help="Diga a base de comparação necessária.",
        item_class=ItemClass.DECISION,
        field_type=FieldType.TEXT,
        example="Orçamento fixo (fixed_budget) sob o mesmo desenho.",
    ),
    _a2(
        id="A2.15",
        key="known_risks",
        label="Riscos conhecidos",
        help="Diga riscos como parada prematura, instabilidade, valor zero ou dependência.",
        item_class=ItemClass.FREE_TEXT,
        field_type=FieldType.TEXT,
        example="Exatidão abaixo do nível nominal fora da hipótese iid e sob cauda pesada.",
    ),
    _a2(
        id="A2.16",
        key="compatibility",
        label="Compatibilidade preliminar",
        help="Escolha compatível, incerta ou incompatível com o perfil, e justifique. Se for "
        "incerta, registre na justificativa a hipótese que o A3 avalia. Um método "
        "incompativel_com_perfil não roda e fica entre os métodos excluídos.",
        item_class=ItemClass.DECISION,
        field_type=FieldType.ENUM,
        section="§5.2, §4.3",
        choices=COMPATIBILITY_VALUES,
        example="incerta",
    ),
    _a2(
        id="A2.17",
        key="eligible_for_a5",
        label="Elegível ao A5 (eligible_for_a5)",
        help="Diga se o método recebe A5. Na justificativa, diga o objetivo avaliado.",
        item_class=ItemClass.DECISION,
        field_type=FieldType.BOOLEAN,
        section="§5.2, §4.3",
        example=True,
    ),
    _a2(
        id="A2.18",
        key="forbidden_transfer",
        label="Transferência proibida",
        help="Diga as condições que o cartão não cobre.",
        item_class=ItemClass.FREE_TEXT,
        field_type=FieldType.TEXT,
        example="Não estender a garantia para precisão relativa, discretização, truncamento "
        "ou distribuições que a fonte não cobre.",
    ),
)

# A3 items that the execution configuration does not keep (specification 2026-10-21, §3.3).
PROTOCOL_FIELDS: tuple[FieldSpec, ...] = (
    _a3(
        id="U01",
        key="reference_sufficiency",
        label="Suficiência e limites da referência",
        help="Diga o critério de suficiência da referência r e os limites dela. O valor de r "
        "e o plano da referência ficam na configuração de execução.",
        item_class=ItemClass.DECISION,
        field_type=FieldType.TEXT,
        section="§5.3, §9",
        example="Uma referência MC independente por condição, com semi-largura relativa alvo "
        "de 0,1% a 99%. Se o alvo falhar, estender pela mesma regra até atingi-lo.",
    ),
    _a3(
        id="U03",
        key="adverse_assumptions",
        label="Pressuposto testado por condição adversa",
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
        label="Propósitos de seed já usados",
        help="Liste os propósitos de seed das rodadas anteriores. A campanha principal usa um "
        "ramo novo e não reutiliza os planos dos pilotos.",
        item_class=ItemClass.DECISION,
        field_type=FieldType.LIST,
        item_type=FieldType.INTEGER,
        section="§5.3, §5.6",
        example=[0, 1, 2, 4],
    ),
    _a3(
        id="U09",
        key="numeric_tolerances",
        label="Tolerâncias numéricas",
        help="Dê rtol e atol da comparação de repetição. Entradas, ids, chaves de fluxo, "
        "contagens e estados têm comparação exata.",
        item_class=ItemClass.DECISION,
        field_type=FieldType.MAPPING,
        section="§5.3, §10.3",
        parts=(Part("rtol", "rtol", FieldType.NUMBER), Part("atol", "atol", FieldType.NUMBER)),
        example={"rtol": 1e-12, "atol": 1e-10},
    ),
    _a3(
        id="U11",
        key="selection",
        label="Seleção condicional e δ",
        help="Diga a regra de seleção entre os adequados e a diferença material δ. Fixe os "
        "dois antes da rodada.",
        item_class=ItemClass.DECISION,
        field_type=FieldType.MAPPING,
        section="§5.3, §6",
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
        id="U12",
        key="unused_extensions",
        label="Extensões não usadas",
        help="Para cada extensão que o A3 não ativa, dê o motivo.",
        item_class=ItemClass.DECISION,
        field_type=FieldType.MAPPING,
        item_type=FieldType.TEXT,
        choices=tuple(EXTENSIONS),
        example={
            "post_stop_retreat": "A campanha não coleta a trajetória depois da parada.",
            "false_plateau": "A v0.3 não o define de forma operacional.",
            "local_stability": "A v0.3 não a define de forma operacional.",
            "overshoot": "A v0.3 não o define de forma operacional.",
        },
    ),
    _a3(
        id="U17",
        key="failures_and_exclusions",
        label="Falhas e exclusões",
        help="Diga como tratar execuções ausentes, inválidas e duplicadas, exceções, retries, "
        "source_exhausted, failed e n_max_reached.",
        item_class=ItemClass.DECISION,
        field_type=FieldType.TEXT,
        example="Sem retry automático. Uma falha técnica preserva a evidência e interrompe a "
        "rodada para diagnóstico. n_max_reached e budget_insufficient entram nas taxas e "
        "falham o S1. source_exhausted e failed são investigação T.",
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
        help="Diga as condições em que a conclusão não vale. Parta do A1.13.",
        item_class=ItemClass.FREE_TEXT,
        field_type=FieldType.TEXT,
        example="Cenário sintético; o consumo é métrica da bancada. Não vale para ASA/AsaPy "
        "original, outros modelos, outras intensidades das adversas, outros lotes ou outro "
        "n_max.",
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
        section="§5.3, §5.6",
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
        section="§5.3, §12.4",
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
    CARD = "cartão do A2"
    EXECUTION = "configuração de execução"
    CODE_RULE = "regra determinística no código"
    PROTOCOL = "protocolo do A3"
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
    section: str = "§5.3"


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
        "§5.3, §9",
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
    UItem("U07", "Batch e checkpoints", (_src(Source.CARD, "parameters"),)),
    UItem(
        "U08",
        "Seeds",
        (
            _src(Source.EXECUTION, "master_seed", "campaigns.purpose", "reference_plan"),
            _src(Source.PROTOCOL, "used_seed_purposes"),
        ),
    ),
    UItem(
        "U09",
        "Requisitos T",
        (
            _src(Source.CODE_RULE, "sandbox_aero.study.paired_campaign"),
            _src(Source.PROTOCOL, "numeric_tolerances"),
        ),
    ),
    UItem("U10", "Requisitos S", (_src(Source.EXECUTION, "requirements"),)),
    UItem("U11", "Métricas P", (_src(Source.PROTOCOL, "selection"),)),
    UItem("U12", "Diagnósticos D", (_src(Source.PROTOCOL, "unused_extensions"),)),
    UItem(
        "U13",
        "Precisão Monte Carlo",
        (_src(Source.CODE_RULE, "sandbox_aero.study.monte_carlo_precision"),),
        "§5.3, §8",
    ),
    UItem("U14", "Número de campanhas", (_src(Source.EXECUTION, "campaigns.count"),), "§5.3, §8"),
    UItem(
        "U15",
        "Modo de avaliação",
        (_src(Source.CODE_RULE, "sandbox_aero.study.paired_campaign"),),
        "§5.3, §4.4",
    ),
    UItem(
        "U16",
        "Semântica de custo",
        (_src(Source.CODE_RULE, "sandbox_aero.reporting.campaign_results"),),
        "§5.3, §5.4",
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
        "Estados A5",
        (_src(Source.CODE_RULE, "sandbox_aero.study.adequacy"),),
        "§5.3, §5.5",
    ),
    UItem(
        "U21",
        "Proveniência",
        (_src(Source.FREEZE, "manifest.json: configuração, versões, hashes e ambiente"),),
        "§5.3, §10",
    ),
    UItem(
        "U22",
        "Commit limpo",
        (_src(Source.FREEZE, "manifest.json: revisão e estado da árvore Git"),),
        "§5.3, §10.2",
    ),
    UItem(
        "U23",
        "Pacote de reprodução humana",
        (_src(Source.FREEZE, "manifest.json: checksums dos arquivos congelados"),),
        "§5.3, §10.3",
    ),
    UItem("U24", "Limites de transferência", (_src(Source.PROTOCOL, "transfer_limits"),)),
    UItem(
        "U25",
        "Versão congelada do A3",
        (
            _src(Source.EXECUTION, "protocol_version"),
            _src(Source.FREEZE, "manifest.json: SHA-256 do A3"),
        ),
    ),
    UItem("U26", "Expectativas prévias", (_src(Source.PROTOCOL, "prior_expectations"),)),
    UItem("U27", "Emendas", (_src(Source.PROTOCOL, "amendments"),), "§5.3, §12.4"),
    UItem(
        "U28",
        "Sensibilidade e favorecimento",
        (_src(Source.PROTOCOL, "sensitivity_and_favoritism"),),
    ),
    UItem(
        "U29",
        "Avaliação da metodologia",
        (_src(Source.CODE_RULE, "sandbox_aero.study.methodology_assessment"),),
        "§5.3, §6",
    ),
)
