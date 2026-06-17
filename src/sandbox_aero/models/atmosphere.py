"""Reduced atmosphere helpers for synthetic route-model calculations.

The density-ratio helper is a deterministic reduced-bench approximation. It is
bounded and explainable for the configured route-scenario altitude range, but it
is not an ISA model and does not depend on external atmosphere data.
"""

from math import exp, isfinite

DEFAULT_DENSITY_SCALE_HEIGHT_FT = 22_000.0


def calculate_density_ratio(
    altitude_ft: float,
    *,
    density_scale_height_ft: float = DEFAULT_DENSITY_SCALE_HEIGHT_FT,
) -> float:
    """Calculate a reduced density ratio for a positive altitude in feet."""
    _validate_positive_finite("altitude_ft", altitude_ft)
    _validate_positive_finite("density_scale_height_ft", density_scale_height_ft)

    density_ratio = exp(-altitude_ft / density_scale_height_ft)
    _validate_positive_finite("density_ratio", density_ratio)
    return density_ratio


def _validate_positive_finite(field_name: str, value: float) -> None:
    if not isfinite(value):
        raise ValueError(f"{field_name} must be finite")
    if value <= 0.0:
        raise ValueError(f"{field_name} must be positive")


__all__ = (
    "DEFAULT_DENSITY_SCALE_HEIGHT_FT",
    "calculate_density_ratio",
)
