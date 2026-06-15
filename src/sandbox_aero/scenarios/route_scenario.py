"""Smoke-scoped synthetic route scenario."""

from dataclasses import dataclass
from random import Random

DEFAULT_SCENARIO_LABEL = "synthetic-route-smoke"
DEFAULT_ROUTE_DISTANCE_NM = 150.0
DEFAULT_ALTITUDE_FT = 25_000.0
DEFAULT_SPEED_KT = 450.0
DEFAULT_SEED = 2026

BASE_FUEL_PER_NM = 5.0
REFERENCE_ALTITUDE_FT = DEFAULT_ALTITUDE_FT
REFERENCE_SPEED_KT = DEFAULT_SPEED_KT
ALTITUDE_MODIFIER_PER_REFERENCE_DELTA = 0.04
ALTITUDE_NORMALIZED_DELTA_MIN = -0.5
ALTITUDE_NORMALIZED_DELTA_MAX = 0.5
SPEED_MODIFIER_PER_REFERENCE_DELTA = 0.06
SPEED_NORMALIZED_DELTA_MIN = -0.5
SPEED_NORMALIZED_DELTA_MAX = 0.5
SEED_VARIABILITY_MIN = -0.015
SEED_VARIABILITY_MAX = 0.015
MODIFIER_BASE = 1.0


@dataclass(frozen=True)
class RouteScenarioInput:
    """Inputs for one simplified synthetic route-economic smoke point."""

    scenario_label: str = DEFAULT_SCENARIO_LABEL
    route_distance_nm: float = DEFAULT_ROUTE_DISTANCE_NM
    altitude_ft: float = DEFAULT_ALTITUDE_FT
    speed_kt: float = DEFAULT_SPEED_KT
    seed: int = DEFAULT_SEED

    def __post_init__(self) -> None:
        """Validate the smoke scenario boundary values."""
        _validate_positive("route_distance_nm", self.route_distance_nm)
        _validate_positive("altitude_ft", self.altitude_ft)
        _validate_positive("speed_kt", self.speed_kt)


@dataclass(frozen=True)
class RouteScenarioResult:
    """Outputs from one simplified synthetic route-economic smoke point."""

    scenario_input: RouteScenarioInput
    fuel_consumed: float
    time_of_flight_hours: float


def run_route_scenario(scenario_input: RouteScenarioInput) -> RouteScenarioResult:
    """Run one smoke-level synthetic route scenario point."""
    time_of_flight_hours = scenario_input.route_distance_nm / scenario_input.speed_kt
    fuel_consumed = (
        scenario_input.route_distance_nm
        * BASE_FUEL_PER_NM
        * _altitude_modifier(scenario_input.altitude_ft)
        * _speed_modifier(scenario_input.speed_kt)
        * _seed_modifier(scenario_input.seed)
    )

    return RouteScenarioResult(
        scenario_input=scenario_input,
        fuel_consumed=fuel_consumed,
        time_of_flight_hours=time_of_flight_hours,
    )


def _validate_positive(field_name: str, value: float) -> None:
    if value <= 0:
        raise ValueError(f"{field_name} must be positive for the synthetic route smoke scenario")


def _altitude_modifier(altitude_ft: float) -> float:
    normalized_delta = (REFERENCE_ALTITUDE_FT - altitude_ft) / REFERENCE_ALTITUDE_FT
    bounded_delta = _clamp(
        normalized_delta,
        minimum=ALTITUDE_NORMALIZED_DELTA_MIN,
        maximum=ALTITUDE_NORMALIZED_DELTA_MAX,
    )
    return MODIFIER_BASE + ALTITUDE_MODIFIER_PER_REFERENCE_DELTA * bounded_delta


def _speed_modifier(speed_kt: float) -> float:
    normalized_delta = (speed_kt - REFERENCE_SPEED_KT) / REFERENCE_SPEED_KT
    bounded_delta = _clamp(
        normalized_delta,
        minimum=SPEED_NORMALIZED_DELTA_MIN,
        maximum=SPEED_NORMALIZED_DELTA_MAX,
    )
    return MODIFIER_BASE + SPEED_MODIFIER_PER_REFERENCE_DELTA * bounded_delta


def _clamp(value: float, *, minimum: float, maximum: float) -> float:
    return min(max(value, minimum), maximum)


def _seed_modifier(seed: int) -> float:
    local_random = Random(seed)
    variability = local_random.uniform(SEED_VARIABILITY_MIN, SEED_VARIABILITY_MAX)
    return MODIFIER_BASE + variability
