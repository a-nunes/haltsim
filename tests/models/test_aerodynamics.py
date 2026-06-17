import importlib
import sys
from math import exp, isfinite

import pytest

from sandbox_aero.models.aerodynamics import (
    DEFAULT_REFERENCE_ALTITUDE_FT,
    DEFAULT_REFERENCE_SPEED_KT,
    DragPolarConfig,
    calculate_drag_coefficient,
    calculate_lift_coefficient,
    calculate_lift_coefficient_from_density_ratio,
    calculate_lift_drag_ratio,
    calculate_lift_drag_ratio_from_coefficients,
)
from sandbox_aero.models.atmosphere import (
    DEFAULT_DENSITY_SCALE_HEIGHT_FT,
    calculate_density_ratio,
)


@pytest.mark.parametrize("altitude_ft", [10_000.0, 25_000.0, 35_000.0])
def test_density_ratio_is_finite_positive_in_configured_altitude_range(altitude_ft):
    density_ratio = calculate_density_ratio(altitude_ft)

    assert isfinite(density_ratio)
    assert 0.0 < density_ratio < 1.0


def test_density_ratio_uses_reduced_exponential_scale_height():
    altitude_ft = 25_000.0

    density_ratio = calculate_density_ratio(altitude_ft)

    assert density_ratio == pytest.approx(exp(-altitude_ft / DEFAULT_DENSITY_SCALE_HEIGHT_FT))


def test_density_ratio_decreases_with_altitude():
    lower_altitude_ratio = calculate_density_ratio(10_000.0)
    higher_altitude_ratio = calculate_density_ratio(35_000.0)

    assert higher_altitude_ratio < lower_altitude_ratio


@pytest.mark.parametrize("altitude_ft", [0.0, -1.0, float("inf"), float("nan")])
def test_density_ratio_rejects_invalid_altitudes(altitude_ft):
    with pytest.raises(ValueError, match="altitude_ft"):
        calculate_density_ratio(altitude_ft)


@pytest.mark.parametrize("density_scale_height_ft", [0.0, -1.0, float("inf"), float("nan")])
def test_density_ratio_rejects_invalid_scale_height(density_scale_height_ft):
    with pytest.raises(ValueError, match="density_scale_height_ft"):
        calculate_density_ratio(25_000.0, density_scale_height_ft=density_scale_height_ft)


def test_lift_coefficient_is_positive_and_matches_reference_point():
    config = DragPolarConfig(reference_lift_coefficient=0.55)

    lift_coefficient = calculate_lift_coefficient(
        DEFAULT_REFERENCE_ALTITUDE_FT,
        DEFAULT_REFERENCE_SPEED_KT,
        config,
    )

    assert isfinite(lift_coefficient)
    assert lift_coefficient == pytest.approx(config.reference_lift_coefficient)
    assert lift_coefficient > 0.0


def test_lift_coefficient_changes_with_altitude_and_speed():
    baseline_lift_coefficient = calculate_lift_coefficient(25_000.0, 450.0)
    higher_altitude_lift_coefficient = calculate_lift_coefficient(30_000.0, 450.0)
    faster_lift_coefficient = calculate_lift_coefficient(25_000.0, 500.0)

    assert higher_altitude_lift_coefficient != baseline_lift_coefficient
    assert faster_lift_coefficient != baseline_lift_coefficient
    assert higher_altitude_lift_coefficient > baseline_lift_coefficient
    assert faster_lift_coefficient < baseline_lift_coefficient


def test_lift_coefficient_from_density_ratio_rejects_invalid_density_ratio():
    with pytest.raises(ValueError, match="density_ratio"):
        calculate_lift_coefficient_from_density_ratio(
            0.0,
            450.0,
            reference_density_ratio=calculate_density_ratio(25_000.0),
            reference_speed_kt=DEFAULT_REFERENCE_SPEED_KT,
        )


@pytest.mark.parametrize("speed_kt", [0.0, -1.0, float("inf"), float("nan")])
def test_lift_coefficient_rejects_invalid_speed(speed_kt):
    with pytest.raises(ValueError, match="speed_kt"):
        calculate_lift_coefficient(25_000.0, speed_kt)


def test_drag_coefficient_is_positive_and_uses_parabolic_polar():
    config = DragPolarConfig(
        zero_lift_drag_coefficient=0.025,
        induced_drag_factor=0.045,
    )
    lift_coefficient = 0.60

    drag_coefficient = calculate_drag_coefficient(lift_coefficient, config)

    assert isfinite(drag_coefficient)
    assert drag_coefficient == pytest.approx(0.025 + 0.045 * lift_coefficient**2)
    assert drag_coefficient > 0.0


@pytest.mark.parametrize("lift_coefficient", [0.0, -1.0, float("inf"), float("nan")])
def test_drag_coefficient_rejects_invalid_lift_coefficient(lift_coefficient):
    with pytest.raises(ValueError, match="lift_coefficient"):
        calculate_drag_coefficient(lift_coefficient)


def test_lift_drag_ratio_is_finite_positive_for_valid_inputs():
    lift_drag_ratio = calculate_lift_drag_ratio(25_000.0, 450.0)

    assert isfinite(lift_drag_ratio)
    assert lift_drag_ratio > 0.0


def test_lift_drag_ratio_changes_detectably_with_altitude_and_speed():
    baseline_lift_drag_ratio = calculate_lift_drag_ratio(25_000.0, 450.0)
    higher_altitude_lift_drag_ratio = calculate_lift_drag_ratio(30_000.0, 450.0)
    faster_lift_drag_ratio = calculate_lift_drag_ratio(25_000.0, 500.0)

    assert higher_altitude_lift_drag_ratio != baseline_lift_drag_ratio
    assert faster_lift_drag_ratio != baseline_lift_drag_ratio


def test_lift_drag_ratio_from_coefficients_rejects_invalid_drag_coefficient():
    with pytest.raises(ValueError, match="drag_coefficient"):
        calculate_lift_drag_ratio_from_coefficients(0.55, 0.0)


@pytest.mark.parametrize(
    ("field_name", "invalid_value"),
    [
        ("zero_lift_drag_coefficient", 0.0),
        ("zero_lift_drag_coefficient", -1.0),
        ("zero_lift_drag_coefficient", float("inf")),
        ("zero_lift_drag_coefficient", float("nan")),
        ("induced_drag_factor", 0.0),
        ("induced_drag_factor", -1.0),
        ("induced_drag_factor", float("inf")),
        ("induced_drag_factor", float("nan")),
        ("reference_lift_coefficient", 0.0),
        ("reference_lift_coefficient", -1.0),
        ("reference_lift_coefficient", float("inf")),
        ("reference_lift_coefficient", float("nan")),
    ],
)
def test_drag_polar_config_rejects_invalid_coefficients(field_name, invalid_value):
    with pytest.raises(ValueError, match=field_name):
        DragPolarConfig(**{field_name: invalid_value})


def test_atmosphere_and_aerodynamics_import_without_stdout_stderr_or_file_writes(
    capsys,
    tmp_path,
    monkeypatch,
):
    monkeypatch.chdir(tmp_path)
    sys.modules.pop("sandbox_aero.models.atmosphere", None)
    sys.modules.pop("sandbox_aero.models.aerodynamics", None)

    atmosphere = importlib.import_module("sandbox_aero.models.atmosphere")
    aerodynamics = importlib.import_module("sandbox_aero.models.aerodynamics")
    captured = capsys.readouterr()

    assert "calculate_density_ratio" in atmosphere.__all__
    assert "calculate_lift_drag_ratio" in aerodynamics.__all__
    assert captured.out == ""
    assert captured.err == ""
    assert list(tmp_path.iterdir()) == []
