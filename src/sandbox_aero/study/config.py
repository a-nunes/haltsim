"""Study configuration adapter: JSON file to frozen settings, plus explicit composition.

The composition maps method names to procedure classes, scenario kinds and condition
kinds to adapters. A new scenario, condition or procedure is one explicit entry here;
the runner and the procedures do not change.
"""

import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, fields
from math import isfinite
from pathlib import Path
from types import MappingProxyType
from typing import Any

from sandbox_aero.models.stochastic import ResidualNoiseConfig, WindModelConfig
from sandbox_aero.sampling.plans import SamplingRange
from sandbox_aero.stopping.asapy_basic_stop_procedure import (
    AsapyBasicStopConfig,
    AsapyBasicStopProcedure,
)
from sandbox_aero.stopping.asapy_inspired_procedure import (
    AsapyInspiredConfig,
    AsapyInspiredProcedure,
)
from sandbox_aero.stopping.chow_robbins_procedure import ChowRobbinsConfig, ChowRobbinsProcedure
from sandbox_aero.stopping.confirmed_fwci_procedure import (
    ConfirmedFWCIConfig,
    ConfirmedFWCIProcedure,
)
from sandbox_aero.stopping.fixed_budget_procedure import FixedBudgetConfig, FixedBudgetProcedure
from sandbox_aero.stopping.grouped_contrast_procedure import (
    GroupedContrastConfig,
    GroupedContrastProcedure,
)
from sandbox_aero.stopping.grouped_variance_procedure import (
    GroupedVarianceConfig,
    GroupedVarianceProcedure,
)
from sandbox_aero.stopping.hu_double_sequential_procedure import (
    HuDoubleSequentialConfig,
    HuDoubleSequentialProcedure,
)
from sandbox_aero.stopping.hu_multistage_procedure import HuMultistageConfig, HuMultistageProcedure
from sandbox_aero.stopping.naive_fwci_procedure import NaiveFWCIConfig, NaiveFWCIProcedure
from sandbox_aero.stopping.procedures import Procedure
from sandbox_aero.stopping.relative_magnitude_procedure import (
    RelativeMagnitudeConfig,
    RelativeMagnitudeProcedure,
)
from sandbox_aero.stopping.steland_chang_procedure import StelandChangConfig, StelandChangProcedure
from sandbox_aero.stopping.sts_relative_procedure import STSRelativeConfig, STSRelativeProcedure
from sandbox_aero.study.conditioned_route import StudyScenario
from sandbox_aero.study.conditions import Condition, NominalCondition
from sandbox_aero.study.day_factor_condition import DayFactorCondition
from sandbox_aero.study.engagement_adapter import EngagementScenario
from sandbox_aero.study.heavy_tail_condition import HeavyTailCondition
from sandbox_aero.study.radar_adapter import RadarScenario
from sandbox_aero.study.requirement_rules import RateRequirement
from sandbox_aero.study.scenario_port import ScenarioPort

PROCEDURES: Mapping[str, tuple[type, type]] = MappingProxyType(
    {
        "relative_magnitude": (RelativeMagnitudeConfig, RelativeMagnitudeProcedure),
        "sts_relative": (STSRelativeConfig, STSRelativeProcedure),
        "chow_robbins": (ChowRobbinsConfig, ChowRobbinsProcedure),
        "steland_chang": (StelandChangConfig, StelandChangProcedure),
        "hu_multistage": (HuMultistageConfig, HuMultistageProcedure),
        "hu_double_sequential": (HuDoubleSequentialConfig, HuDoubleSequentialProcedure),
        "grouped_contrast": (GroupedContrastConfig, GroupedContrastProcedure),
        "grouped_variance": (GroupedVarianceConfig, GroupedVarianceProcedure),
        "naive_fwci": (NaiveFWCIConfig, NaiveFWCIProcedure),
        "confirmed_fwci": (ConfirmedFWCIConfig, ConfirmedFWCIProcedure),
        "asapy_relative_change": (AsapyInspiredConfig, AsapyInspiredProcedure),
        "asapy_basic_stop": (AsapyBasicStopConfig, AsapyBasicStopProcedure),
        "fixed_budget": (FixedBudgetConfig, FixedBudgetProcedure),
    }
)
METHOD_ROLES = frozenset({"candidate", "diagnostic_baseline", "fixed_budget_baseline"})
DERIVED_HALF_WIDTH = "absolute_half_width"  # d = relative_precision * r of the condition
FIXED_BUDGET_SIZE = "sample_count"  # n_max of the condition, for the fixed budget
DEFAULT_SCENARIO_KIND = "route"


@dataclass(frozen=True)
class ReferenceValue:
    value: float
    source: str
    summary_sha256: str | None

    def __post_init__(self) -> None:
        if not isfinite(self.value) or self.value <= 0:
            raise ValueError("reference value must be finite and positive")


@dataclass(frozen=True)
class ConditionSpec:
    name: str
    index: int
    n_max: int
    model: Condition | None  # None when the scenario owns its draws (kinds without conditions)
    reference_model: Condition | None
    reference: ReferenceValue | None
    settings: Mapping[str, Any]


@dataclass(frozen=True)
class MethodSpec:
    name: str
    label: str
    role: str
    family: str
    eligible_for_a5: bool
    parameters: Mapping[str, Any]

    def __post_init__(self) -> None:
        if self.role not in METHOD_ROLES:
            raise ValueError(f"method role must be one of {sorted(METHOD_ROLES)}")


@dataclass(frozen=True)
class ExcludedMethod:
    """Eligible method that does not run; it keeps its declared A5 state (A2)."""

    name: str
    label: str
    role: str
    family: str
    a5_state: str
    reason: str


@dataclass(frozen=True)
class ReferencePlan:
    preliminary_purpose: int
    final_purpose: int
    preliminary_sample_count: int
    relative_half_width_target: float
    confidence_level: float

    def __post_init__(self) -> None:
        if self.preliminary_purpose == self.final_purpose:
            raise ValueError("preliminary and final references need distinct purposes")
        _positive_int("preliminary_sample_count", self.preliminary_sample_count, minimum=2)


@dataclass(frozen=True)
class EvaluationRules:
    relative_precision: float
    rate_confidence_level: float
    mean_confidence_level: float
    s1: RateRequirement
    s2: RateRequirement
    accuracy: RateRequirement

    def requirements(self) -> dict[str, RateRequirement]:
        return {"S1": self.s1, "S2": self.s2, "accuracy": self.accuracy}


@dataclass(frozen=True)
class StudyConfig:
    protocol_version: str
    master_seed: int
    scenario: ScenarioPort
    reference_plan: ReferencePlan
    campaign_purpose: int
    campaign_count: int
    conditions: tuple[ConditionSpec, ...]
    methods: tuple[MethodSpec, ...]
    excluded_methods: tuple[ExcludedMethod, ...]
    rules: EvaluationRules

    def __post_init__(self) -> None:
        _positive_int("campaign_count", self.campaign_count)
        for group in (self.conditions, self.methods):
            names = [item.name for item in group]
            if len(set(names)) != len(names):
                raise ValueError("condition and method names must be unique")
        if len({c.index for c in self.conditions}) != len(self.conditions):
            raise ValueError("condition indexes must be unique")
        purposes = {self.reference_plan.preliminary_purpose, self.reference_plan.final_purpose}
        if self.campaign_purpose in purposes:
            raise ValueError("campaign purpose must differ from the reference purposes")
        unknown = {m.name for m in self.methods} - set(PROCEDURES)
        if unknown:
            raise ValueError(f"unknown methods: {sorted(unknown)}")

    def condition(self, name: str) -> ConditionSpec:
        for condition in self.conditions:
            if condition.name == name:
                return condition
        raise ValueError(f"unknown condition: {name}")

    def select(
        self, *, conditions: tuple[str, ...] | None, methods: tuple[str, ...] | None
    ) -> "StudyConfig":
        """Subsets for small runs (e.g. only C03 under the nominal condition)."""
        kept_conditions = (
            self.conditions if conditions is None else tuple(map(self.condition, conditions))
        )
        known = {m.name: m for m in self.methods}
        if methods is not None and set(methods) - set(known):
            raise ValueError(f"unknown methods: {sorted(set(methods) - set(known))}")
        kept_methods = self.methods if methods is None else tuple(known[name] for name in methods)
        return StudyConfig(
            self.protocol_version,
            self.master_seed,
            self.scenario,
            self.reference_plan,
            self.campaign_purpose,
            self.campaign_count,
            kept_conditions,
            kept_methods,
            self.excluded_methods,
            self.rules,
        )


def derived_parameters(name: str) -> frozenset[str]:
    """Procedure parameters that ``procedure_settings`` sets per condition, never the config."""
    config_class, _ = PROCEDURES[name]
    if config_class is FixedBudgetConfig:
        return frozenset({FIXED_BUDGET_SIZE})
    return frozenset({DERIVED_HALF_WIDTH} & {f.name for f in fields(config_class)})


def procedure_settings(method: MethodSpec, *, n_max: int, half_width_target: float) -> Any:
    """Resolve per-condition values: ``d`` for absolute-width rules, ``n_max`` for Fixed."""
    config_class, _ = PROCEDURES[method.name]
    parameters = dict(method.parameters or {})
    derived = derived_parameters(method.name)
    if parameters.keys() & (derived | {DERIVED_HALF_WIDTH}):
        raise ValueError(f"{method.name}: derived parameters must not be set in the config")
    if DERIVED_HALF_WIDTH in derived:
        parameters[DERIVED_HALF_WIDTH] = half_width_target
    if FIXED_BUDGET_SIZE in derived:
        parameters[FIXED_BUDGET_SIZE] = n_max
    return config_class(**parameters)


def create_procedure(method: MethodSpec, settings: Any) -> Procedure:
    return PROCEDURES[method.name][1](settings)


def load_study_config(path: Path) -> StudyConfig:
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        return parse_study_config(raw)
    except (KeyError, TypeError, json.JSONDecodeError) as error:
        raise ValueError(f"invalid study config {path}: {error!r}") from error


def parse_study_config(raw: Mapping[str, Any]) -> StudyConfig:
    scenario, conditions = _parse_scenario(raw["scenario"], raw["conditions"])
    requirements = raw["requirements"]
    return StudyConfig(
        protocol_version=raw["protocol_version"],
        master_seed=raw["master_seed"],
        scenario=scenario,
        reference_plan=ReferencePlan(**raw["reference_plan"]),
        campaign_purpose=raw["campaigns"]["purpose"],
        campaign_count=raw["campaigns"]["count"],
        conditions=conditions,
        methods=tuple(MethodSpec(**item) for item in raw["methods"]),
        excluded_methods=tuple(ExcludedMethod(**item) for item in raw["excluded_methods"]),
        rules=EvaluationRules(
            relative_precision=requirements["relative_precision"],
            rate_confidence_level=requirements["rate_confidence_level"],
            mean_confidence_level=requirements["mean_confidence_level"],
            s1=RateRequirement(**requirements["S1"]),
            s2=RateRequirement(**requirements["S2"]),
            accuracy=RateRequirement(**requirements["accuracy"]),
        ),
    )


def scenario_kind(raw: Mapping[str, Any]) -> Any:
    """Kind of a scenario section; a section without the key is a route (older studies)."""
    return raw.get("kind", DEFAULT_SCENARIO_KIND)


def _parse_scenario(
    raw: Mapping[str, Any], conditions: Sequence[Mapping[str, Any]]
) -> tuple[ScenarioPort, tuple[ConditionSpec, ...]]:
    kind = scenario_kind(raw)
    if kind not in SCENARIO_PARSERS:
        raise ValueError(f"unknown scenario kind: {kind}")
    return SCENARIO_PARSERS[kind](raw, conditions)


def _ranges(raw: Mapping[str, Any]) -> tuple[SamplingRange, SamplingRange]:
    return SamplingRange(*raw["altitude_range_ft"]), SamplingRange(*raw["speed_range_kt"])


def _parse_route(
    raw: Mapping[str, Any], conditions: Sequence[Mapping[str, Any]]
) -> tuple[ScenarioPort, tuple[ConditionSpec, ...]]:
    altitude_range, speed_range = _ranges(raw)
    wind = WindModelConfig(raw["wind_mean_kt"], raw["wind_standard_deviation_kt"])
    noise = ResidualNoiseConfig(raw["noise_sigma"])
    route = StudyScenario(
        label=raw["label"],
        route_distance_nm=raw["route_distance_nm"],
        altitude_range=altitude_range,
        speed_range=speed_range,
        sampling_method=raw["sampling_method"],
    )
    return route, tuple(_parse_condition(item, wind, noise) for item in conditions)


def _parse_engagement(
    raw: Mapping[str, Any], conditions: Sequence[Mapping[str, Any]]
) -> tuple[ScenarioPort, tuple[ConditionSpec, ...]]:
    altitude_range, speed_range = _ranges(raw)
    scenario = EngagementScenario(
        raw["label"], altitude_range, speed_range, raw["sampling_method"], raw["response"]
    )
    return scenario, tuple(_parse_nominal_only(item, "engagement") for item in conditions)


def _parse_radar(
    raw: Mapping[str, Any], conditions: Sequence[Mapping[str, Any]]
) -> tuple[ScenarioPort, tuple[ConditionSpec, ...]]:
    altitude_range, speed_range = _ranges(raw)
    rcs_range = SamplingRange(*raw["rcs_range_m2"])
    scenario = RadarScenario(
        raw["label"], altitude_range, speed_range, rcs_range, raw["sampling_method"]
    )
    return scenario, tuple(_parse_nominal_only(item, "radar") for item in conditions)


def _parse_nominal_only(item: Mapping[str, Any], kind: str) -> ConditionSpec:
    """Decision of 2026-10-30: adverse conditions exist only in the route scenario."""
    if item["model"] != {"kind": "nominal"}:
        raise ValueError(f"scenario kind {kind} accepts only the nominal condition")
    return _condition_spec(item, None, None, {"kind": "nominal"})


def _parse_condition(
    item: Mapping[str, Any], wind: WindModelConfig, noise: ResidualNoiseConfig
) -> ConditionSpec:
    settings = dict(item["model"])
    kind = settings.pop("kind")
    if kind == "nominal":
        model = reference_model = NominalCondition(wind, noise)
    elif kind == "heavy_tail":
        model = reference_model = HeavyTailCondition(
            settings["event_probability"],
            WindModelConfig(
                settings["event_wind_mean_kt"], settings["event_wind_standard_deviation_kt"]
            ),
            wind,
            noise,
        )
    elif kind == "day_factor":
        day_factor = ResidualNoiseConfig(settings["day_factor_sigma"])
        model = DayFactorCondition(day_factor, settings["block_size"], wind, noise)
        # The reference needs independent samples (A3 U01, iid formula): the A3 sets
        # reference_block_size = 1, one day factor per sample (author decision, 2026-10-20).
        reference_model = DayFactorCondition(
            day_factor, settings["reference_block_size"], wind, noise
        )
    else:
        raise ValueError(f"unknown condition kind: {kind}")
    return _condition_spec(item, model, reference_model, {"kind": kind, **settings})


def _condition_spec(
    item: Mapping[str, Any],
    model: Condition | None,
    reference_model: Condition | None,
    settings: Mapping[str, Any],
) -> ConditionSpec:
    reference = item["reference"]
    _positive_int("n_max", item["n_max"])
    return ConditionSpec(
        name=item["name"],
        index=item["index"],
        n_max=item["n_max"],
        model=model,
        reference_model=reference_model,
        reference=None if reference is None else ReferenceValue(**reference),
        settings=MappingProxyType(settings),
    )


def _positive_int(name: str, value: int, *, minimum: int = 1) -> None:
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise ValueError(f"{name} must be an integer >= {minimum}")


# Scenario kinds and their parsers: a new scenario kind is one explicit entry here, plus
# its form parts in ``protocol_schema.SCENARIO_KIND_PARTS``.
SCENARIO_PARSERS = MappingProxyType(
    {"route": _parse_route, "engagement": _parse_engagement, "radar": _parse_radar}
)
# Decision of 2026-10-30: adverse conditions exist only in the route scenario.
NOMINAL_ONLY_SCENARIOS = frozenset({"engagement", "radar"})
