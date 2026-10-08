"""Synthetic route-model scenario composition."""

from collections.abc import Callable
from dataclasses import dataclass
from math import isfinite

import numpy as np

from sandbox_aero.models.aerodynamics import calculate_lift_drag_ratio
from sandbox_aero.models.route_fuel import RouteFuelResult, calculate_route_fuel
from sandbox_aero.models.stochastic import (
    calculate_lognormal_noise_factor,
    sample_wind_component_kt,
)

DEFAULT_SCENARIO_LABEL = "synthetic-route-model-v1"
DEFAULT_ROUTE_DISTANCE_NM = 150.0
DEFAULT_ALTITUDE_FT = 25_000.0
DEFAULT_SPEED_KT = 450.0
DEFAULT_SEED = 2026


@dataclass(frozen=True)
class RouteScenarioInput:
    """Inputs for one reduced synthetic route-model point."""

    scenario_label: str = DEFAULT_SCENARIO_LABEL
    route_distance_nm: float = DEFAULT_ROUTE_DISTANCE_NM
    altitude_ft: float = DEFAULT_ALTITUDE_FT
    speed_kt: float = DEFAULT_SPEED_KT
    seed: int = DEFAULT_SEED

    def __post_init__(self) -> None:
        """Validate the synthetic route-model boundary values."""
        _validate_positive_finite("route_distance_nm", self.route_distance_nm)
        _validate_positive_finite("altitude_ft", self.altitude_ft)
        _validate_positive_finite("speed_kt", self.speed_kt)


@dataclass(frozen=True)
class RouteScenarioResult:
    """Outputs and diagnostics from one synthetic route-model point."""

    scenario_input: RouteScenarioInput
    fuel_consumed: float
    time_of_flight_hours: float
    wind_component_kt: float
    noise_factor: float
    base_fuel_consumed: float
    ground_speed_kt: float
    lift_drag_ratio: float

    def __post_init__(self) -> None:
        """Validate scenario result diagnostics before exposing them to callers."""
        if not isinstance(self.scenario_input, RouteScenarioInput):
            raise ValueError("scenario_input must be a RouteScenarioInput")
        _validate_positive_finite("fuel_consumed", self.fuel_consumed)
        _validate_positive_finite("time_of_flight_hours", self.time_of_flight_hours)
        _validate_finite("wind_component_kt", self.wind_component_kt)
        _validate_positive_finite("noise_factor", self.noise_factor)
        _validate_positive_finite("base_fuel_consumed", self.base_fuel_consumed)
        _validate_positive_finite("ground_speed_kt", self.ground_speed_kt)
        _validate_positive_finite("lift_drag_ratio", self.lift_drag_ratio)


def run_route_scenario(scenario_input: RouteScenarioInput) -> RouteScenarioResult:
    """Run one reduced synthetic route-model point from explicit sample seed state."""
    return run_composed_route_scenario(
        scenario_input,
        wind_model=sample_wind_component_kt,
        noise_model=calculate_lognormal_noise_factor,
        aerodynamic_model=calculate_lift_drag_ratio,
        fuel_model=calculate_route_fuel,
    )


def run_composed_route_scenario(
    scenario_input: RouteScenarioInput,
    *,
    wind_model: Callable[[np.random.Generator], float] = sample_wind_component_kt,
    noise_model: Callable[[np.random.Generator], float] = calculate_lognormal_noise_factor,
    aerodynamic_model: Callable[[float, float], float] = calculate_lift_drag_ratio,
    fuel_model: Callable[..., RouteFuelResult] = calculate_route_fuel,
) -> RouteScenarioResult:
    """Compose route-specific models; default draw order remains wind then noise.

    Injected models own their parameters and validation. They must return values
    compatible with the route result; this is not a universal physical-model API.
    """
    rng = np.random.default_rng(scenario_input.seed)
    wind_component_kt = wind_model(rng)
    noise_factor = noise_model(rng)
    lift_drag_ratio = aerodynamic_model(
        scenario_input.altitude_ft,
        scenario_input.speed_kt,
    )
    fuel_result = fuel_model(
        route_distance_nm=scenario_input.route_distance_nm,
        speed_kt=scenario_input.speed_kt,
        lift_drag_ratio=lift_drag_ratio,
        wind_component_kt=wind_component_kt,
        noise_factor=noise_factor,
    )
    time_of_flight_hours = scenario_input.route_distance_nm / fuel_result.ground_speed_kt

    return RouteScenarioResult(
        scenario_input=scenario_input,
        fuel_consumed=fuel_result.fuel_consumed,
        time_of_flight_hours=time_of_flight_hours,
        wind_component_kt=wind_component_kt,
        noise_factor=noise_factor,
        base_fuel_consumed=fuel_result.base_fuel_consumed,
        ground_speed_kt=fuel_result.ground_speed_kt,
        lift_drag_ratio=fuel_result.lift_drag_ratio,
    )


def _validate_finite(field_name: str, value: float) -> None:
    if not isfinite(value):
        raise ValueError(f"{field_name} must be finite for the synthetic route model v1 scenario")


def _validate_positive_finite(field_name: str, value: float) -> None:
    _validate_finite(field_name, value)
    if value <= 0.0:
        raise ValueError(f"{field_name} must be positive for the synthetic route model v1 scenario")


__all__ = (
    "DEFAULT_ALTITUDE_FT",
    "DEFAULT_ROUTE_DISTANCE_NM",
    "DEFAULT_SCENARIO_LABEL",
    "DEFAULT_SEED",
    "DEFAULT_SPEED_KT",
    "RouteScenarioInput",
    "RouteScenarioResult",
    "run_route_scenario",
)
