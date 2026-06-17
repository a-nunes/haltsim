"""Breguet-inspired route fuel helpers for the synthetic bench.

This module owns reduced route-fuel calculations that combine model inputs into
fuel diagnostics. The formulas are normalized, synthetic, and side-effect free;
they do not perform IO, CLI parsing, pandas construction, campaign
orchestration, or stopping decisions.
"""

from dataclasses import dataclass
from math import isfinite

DEFAULT_SYNTHETIC_THRUST_SPECIFIC_FACTOR = 1.0


def _validate_finite(field_name: str, value: float) -> None:
    if not isfinite(value):
        raise ValueError(f"{field_name} must be finite")


def _validate_positive_finite(field_name: str, value: float) -> None:
    _validate_finite(field_name, value)
    if value <= 0.0:
        raise ValueError(f"{field_name} must be positive")


@dataclass(frozen=True)
class RouteFuelConfig:
    """Reference values for the normalized synthetic route-fuel model."""

    reference_fuel: float = 1_000.0
    reference_distance_nm: float = 150.0
    reference_thrust_specific_factor: float = 1.0
    reference_speed_kt: float = 450.0
    reference_lift_drag_ratio: float = 14.0
    minimum_ground_speed_kt: float = 50.0

    def __post_init__(self) -> None:
        _validate_positive_finite("reference_fuel", self.reference_fuel)
        _validate_positive_finite("reference_distance_nm", self.reference_distance_nm)
        _validate_positive_finite(
            "reference_thrust_specific_factor",
            self.reference_thrust_specific_factor,
        )
        _validate_positive_finite("reference_speed_kt", self.reference_speed_kt)
        _validate_positive_finite(
            "reference_lift_drag_ratio",
            self.reference_lift_drag_ratio,
        )
        _validate_positive_finite("minimum_ground_speed_kt", self.minimum_ground_speed_kt)


@dataclass(frozen=True)
class RouteFuelResult:
    """Traceable reduced fuel output before scenario-level packaging."""

    base_fuel_consumed: float
    fuel_consumed: float
    ground_speed_kt: float
    wind_factor: float
    lift_drag_ratio: float

    def __post_init__(self) -> None:
        _validate_positive_finite("base_fuel_consumed", self.base_fuel_consumed)
        _validate_positive_finite("fuel_consumed", self.fuel_consumed)
        _validate_positive_finite("ground_speed_kt", self.ground_speed_kt)
        _validate_positive_finite("wind_factor", self.wind_factor)
        _validate_positive_finite("lift_drag_ratio", self.lift_drag_ratio)


def calculate_base_fuel_consumed(
    *,
    route_distance_nm: float,
    speed_kt: float,
    lift_drag_ratio: float,
    thrust_specific_factor: float = DEFAULT_SYNTHETIC_THRUST_SPECIFIC_FACTOR,
    config: RouteFuelConfig = RouteFuelConfig(),
) -> float:
    """Calculate normalized Breguet-inspired fuel before wind and residual noise."""
    _validate_positive_finite("route_distance_nm", route_distance_nm)
    _validate_positive_finite("speed_kt", speed_kt)
    _validate_positive_finite("lift_drag_ratio", lift_drag_ratio)
    _validate_positive_finite("thrust_specific_factor", thrust_specific_factor)

    base_fuel_consumed = (
        config.reference_fuel
        * (route_distance_nm / config.reference_distance_nm)
        * (thrust_specific_factor / config.reference_thrust_specific_factor)
        * (config.reference_speed_kt / speed_kt)
        * (config.reference_lift_drag_ratio / lift_drag_ratio)
    )
    _validate_positive_finite("base_fuel_consumed", base_fuel_consumed)
    return base_fuel_consumed


def calculate_ground_speed_kt(
    *,
    speed_kt: float,
    wind_component_kt: float,
    config: RouteFuelConfig = RouteFuelConfig(),
) -> float:
    """Calculate route-aligned ground speed with an explicit positive lower bound."""
    _validate_positive_finite("speed_kt", speed_kt)
    _validate_finite("wind_component_kt", wind_component_kt)

    ground_speed_kt = max(speed_kt + wind_component_kt, config.minimum_ground_speed_kt)
    _validate_positive_finite("ground_speed_kt", ground_speed_kt)
    return ground_speed_kt


def calculate_wind_factor(*, speed_kt: float, ground_speed_kt: float) -> float:
    """Calculate multiplicative fuel factor from airspeed and ground speed."""
    _validate_positive_finite("speed_kt", speed_kt)
    _validate_positive_finite("ground_speed_kt", ground_speed_kt)

    wind_factor = speed_kt / ground_speed_kt
    _validate_positive_finite("wind_factor", wind_factor)
    return wind_factor


def calculate_route_fuel(
    *,
    route_distance_nm: float,
    speed_kt: float,
    lift_drag_ratio: float,
    wind_component_kt: float,
    noise_factor: float,
    thrust_specific_factor: float = DEFAULT_SYNTHETIC_THRUST_SPECIFIC_FACTOR,
    config: RouteFuelConfig = RouteFuelConfig(),
) -> RouteFuelResult:
    """Combine base fuel, wind, and residual noise into final fuel consumed."""
    _validate_positive_finite("noise_factor", noise_factor)

    base_fuel_consumed = calculate_base_fuel_consumed(
        route_distance_nm=route_distance_nm,
        speed_kt=speed_kt,
        lift_drag_ratio=lift_drag_ratio,
        thrust_specific_factor=thrust_specific_factor,
        config=config,
    )
    ground_speed_kt = calculate_ground_speed_kt(
        speed_kt=speed_kt,
        wind_component_kt=wind_component_kt,
        config=config,
    )
    wind_factor = calculate_wind_factor(
        speed_kt=speed_kt,
        ground_speed_kt=ground_speed_kt,
    )
    fuel_consumed = base_fuel_consumed * wind_factor * noise_factor
    _validate_positive_finite("fuel_consumed", fuel_consumed)

    return RouteFuelResult(
        base_fuel_consumed=base_fuel_consumed,
        fuel_consumed=fuel_consumed,
        ground_speed_kt=ground_speed_kt,
        wind_factor=wind_factor,
        lift_drag_ratio=lift_drag_ratio,
    )


__all__ = (
    "DEFAULT_SYNTHETIC_THRUST_SPECIFIC_FACTOR",
    "RouteFuelConfig",
    "RouteFuelResult",
    "calculate_base_fuel_consumed",
    "calculate_ground_speed_kt",
    "calculate_route_fuel",
    "calculate_wind_factor",
)
