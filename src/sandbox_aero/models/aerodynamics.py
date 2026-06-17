"""Synthetic aerodynamic helpers for the reduced route model.

The coefficients are reduced bench parameters for diagnostic variation across
altitude and speed. They are not validated aircraft data.
"""

from dataclasses import dataclass
from math import isfinite

from sandbox_aero.models.atmosphere import calculate_density_ratio

DEFAULT_REFERENCE_ALTITUDE_FT = 25_000.0
DEFAULT_REFERENCE_SPEED_KT = 450.0


def _validate_positive_finite(field_name: str, value: float) -> None:
    if not isfinite(value):
        raise ValueError(f"{field_name} must be finite")
    if value <= 0.0:
        raise ValueError(f"{field_name} must be positive")


@dataclass(frozen=True)
class DragPolarConfig:
    """Synthetic coefficient group for the reduced parabolic drag polar."""

    zero_lift_drag_coefficient: float = 0.025
    induced_drag_factor: float = 0.045
    reference_lift_coefficient: float = 0.55

    def __post_init__(self) -> None:
        _validate_positive_finite(
            "zero_lift_drag_coefficient",
            self.zero_lift_drag_coefficient,
        )
        _validate_positive_finite("induced_drag_factor", self.induced_drag_factor)
        _validate_positive_finite(
            "reference_lift_coefficient",
            self.reference_lift_coefficient,
        )


def calculate_lift_coefficient(
    altitude_ft: float,
    speed_kt: float,
    config: DragPolarConfig = DragPolarConfig(),
) -> float:
    """Calculate synthetic lift coefficient from altitude and speed."""
    _validate_positive_finite("altitude_ft", altitude_ft)
    density_ratio = calculate_density_ratio(altitude_ft)
    reference_density_ratio = calculate_density_ratio(DEFAULT_REFERENCE_ALTITUDE_FT)
    return calculate_lift_coefficient_from_density_ratio(
        density_ratio,
        speed_kt,
        reference_density_ratio=reference_density_ratio,
        reference_speed_kt=DEFAULT_REFERENCE_SPEED_KT,
        config=config,
    )


def calculate_lift_coefficient_from_density_ratio(
    density_ratio: float,
    speed_kt: float,
    *,
    reference_density_ratio: float,
    reference_speed_kt: float,
    config: DragPolarConfig = DragPolarConfig(),
) -> float:
    """Calculate synthetic lift coefficient from reduced density and speed."""
    _validate_positive_finite("density_ratio", density_ratio)
    _validate_positive_finite("speed_kt", speed_kt)
    _validate_positive_finite("reference_density_ratio", reference_density_ratio)
    _validate_positive_finite("reference_speed_kt", reference_speed_kt)

    lift_coefficient = (
        config.reference_lift_coefficient
        * (reference_density_ratio / density_ratio)
        * (reference_speed_kt / speed_kt) ** 2
    )
    _validate_positive_finite("lift_coefficient", lift_coefficient)
    return lift_coefficient


def calculate_drag_coefficient(
    lift_coefficient: float,
    config: DragPolarConfig = DragPolarConfig(),
) -> float:
    """Calculate drag coefficient with a parabolic drag polar."""
    _validate_positive_finite("lift_coefficient", lift_coefficient)

    drag_coefficient = (
        config.zero_lift_drag_coefficient + config.induced_drag_factor * lift_coefficient**2
    )
    _validate_positive_finite("drag_coefficient", drag_coefficient)
    return drag_coefficient


def calculate_lift_drag_ratio(
    altitude_ft: float,
    speed_kt: float,
    config: DragPolarConfig = DragPolarConfig(),
) -> float:
    """Calculate positive synthetic lift-to-drag ratio for valid route inputs."""
    lift_coefficient = calculate_lift_coefficient(altitude_ft, speed_kt, config)
    drag_coefficient = calculate_drag_coefficient(lift_coefficient, config)
    return calculate_lift_drag_ratio_from_coefficients(lift_coefficient, drag_coefficient)


def calculate_lift_drag_ratio_from_coefficients(
    lift_coefficient: float,
    drag_coefficient: float,
) -> float:
    """Calculate lift-to-drag ratio from positive lift and drag coefficients."""
    _validate_positive_finite("lift_coefficient", lift_coefficient)
    _validate_positive_finite("drag_coefficient", drag_coefficient)

    lift_drag_ratio = lift_coefficient / drag_coefficient
    _validate_positive_finite("lift_drag_ratio", lift_drag_ratio)
    return lift_drag_ratio


__all__ = (
    "DEFAULT_REFERENCE_ALTITUDE_FT",
    "DEFAULT_REFERENCE_SPEED_KT",
    "DragPolarConfig",
    "calculate_drag_coefficient",
    "calculate_lift_coefficient",
    "calculate_lift_coefficient_from_density_ratio",
    "calculate_lift_drag_ratio",
    "calculate_lift_drag_ratio_from_coefficients",
)
