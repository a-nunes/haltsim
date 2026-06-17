import importlib
import sys
from math import isfinite

import numpy as np
import pytest

from sandbox_aero.models.aerodynamics import calculate_lift_drag_ratio
from sandbox_aero.models.route_fuel import (
    DEFAULT_SYNTHETIC_THRUST_SPECIFIC_FACTOR,
    RouteFuelConfig,
    RouteFuelResult,
    calculate_base_fuel_consumed,
    calculate_ground_speed_kt,
    calculate_route_fuel,
    calculate_wind_factor,
)
from sandbox_aero.models.stochastic import (
    calculate_lognormal_noise_factor,
    sample_wind_component_kt,
)

BASE_ROUTE_FUEL_INPUTS = {
    "route_distance_nm": 150.0,
    "speed_kt": 450.0,
    "lift_drag_ratio": 14.0,
    "wind_component_kt": 0.0,
    "noise_factor": 1.0,
}


def route_fuel_inputs(**overrides):
    inputs = BASE_ROUTE_FUEL_INPUTS.copy()
    inputs.update(overrides)
    return inputs


def test_base_fuel_is_positive_and_matches_reference_point():
    config = RouteFuelConfig(reference_fuel=1_000.0)

    base_fuel_consumed = calculate_base_fuel_consumed(
        route_distance_nm=config.reference_distance_nm,
        speed_kt=config.reference_speed_kt,
        lift_drag_ratio=config.reference_lift_drag_ratio,
        thrust_specific_factor=config.reference_thrust_specific_factor,
        config=config,
    )

    assert isfinite(base_fuel_consumed)
    assert base_fuel_consumed == pytest.approx(config.reference_fuel)
    assert base_fuel_consumed > 0.0


def test_final_fuel_is_positive_and_traceable_for_representative_inputs():
    result = calculate_route_fuel(
        **route_fuel_inputs(wind_component_kt=-15.0, noise_factor=1.02),
    )

    assert isinstance(result, RouteFuelResult)
    assert isfinite(result.fuel_consumed)
    assert result.base_fuel_consumed > 0.0
    assert result.ground_speed_kt > 0.0
    assert result.wind_factor > 0.0
    assert result.fuel_consumed == pytest.approx(
        result.base_fuel_consumed * result.wind_factor * 1.02,
    )


def test_headwind_produces_larger_wind_factor_than_equivalent_tailwind():
    speed_kt = 450.0
    headwind_ground_speed = calculate_ground_speed_kt(
        speed_kt=speed_kt,
        wind_component_kt=-20.0,
    )
    tailwind_ground_speed = calculate_ground_speed_kt(
        speed_kt=speed_kt,
        wind_component_kt=20.0,
    )

    headwind_factor = calculate_wind_factor(
        speed_kt=speed_kt,
        ground_speed_kt=headwind_ground_speed,
    )
    tailwind_factor = calculate_wind_factor(
        speed_kt=speed_kt,
        ground_speed_kt=tailwind_ground_speed,
    )

    assert headwind_factor > 1.0
    assert tailwind_factor < 1.0
    assert headwind_factor > tailwind_factor


def test_ground_speed_lower_bound_prevents_zero_or_negative_ground_speed():
    config = RouteFuelConfig(minimum_ground_speed_kt=50.0)

    result = calculate_route_fuel(
        **route_fuel_inputs(speed_kt=100.0, wind_component_kt=-250.0),
        config=config,
    )

    assert result.ground_speed_kt == pytest.approx(config.minimum_ground_speed_kt)
    assert result.wind_factor == pytest.approx(2.0)
    assert result.fuel_consumed > 0.0


def test_increasing_route_distance_increases_base_fuel_when_other_inputs_are_fixed():
    shorter_base_fuel = calculate_base_fuel_consumed(
        route_distance_nm=100.0,
        speed_kt=450.0,
        lift_drag_ratio=14.0,
    )
    longer_base_fuel = calculate_base_fuel_consumed(
        route_distance_nm=200.0,
        speed_kt=450.0,
        lift_drag_ratio=14.0,
    )

    assert longer_base_fuel > shorter_base_fuel
    assert longer_base_fuel / shorter_base_fuel == pytest.approx(2.0)


def test_thrust_specific_factor_scales_base_fuel():
    baseline_base_fuel = calculate_base_fuel_consumed(
        route_distance_nm=150.0,
        speed_kt=450.0,
        lift_drag_ratio=14.0,
        thrust_specific_factor=DEFAULT_SYNTHETIC_THRUST_SPECIFIC_FACTOR,
    )
    increased_base_fuel = calculate_base_fuel_consumed(
        route_distance_nm=150.0,
        speed_kt=450.0,
        lift_drag_ratio=14.0,
        thrust_specific_factor=1.2,
    )

    assert increased_base_fuel == pytest.approx(baseline_base_fuel * 1.2)


@pytest.mark.parametrize(
    ("field_name", "invalid_value"),
    [
        ("route_distance_nm", 0.0),
        ("route_distance_nm", -1.0),
        ("route_distance_nm", float("inf")),
        ("route_distance_nm", float("nan")),
        ("speed_kt", 0.0),
        ("speed_kt", -1.0),
        ("speed_kt", float("inf")),
        ("speed_kt", float("nan")),
        ("lift_drag_ratio", 0.0),
        ("lift_drag_ratio", -1.0),
        ("lift_drag_ratio", float("inf")),
        ("lift_drag_ratio", float("nan")),
        ("noise_factor", 0.0),
        ("noise_factor", -1.0),
        ("noise_factor", float("inf")),
        ("noise_factor", float("nan")),
    ],
)
def test_route_fuel_rejects_invalid_core_inputs(field_name, invalid_value):
    with pytest.raises(ValueError, match=field_name):
        calculate_route_fuel(**route_fuel_inputs(**{field_name: invalid_value}))


@pytest.mark.parametrize("invalid_wind_component_kt", [float("inf"), float("nan")])
def test_route_fuel_rejects_non_finite_wind_component(invalid_wind_component_kt):
    with pytest.raises(ValueError, match="wind_component_kt"):
        calculate_route_fuel(
            **route_fuel_inputs(wind_component_kt=invalid_wind_component_kt),
        )


@pytest.mark.parametrize("invalid_thrust_specific_factor", [0.0, -1.0, float("inf"), float("nan")])
def test_base_fuel_rejects_invalid_thrust_specific_factor(invalid_thrust_specific_factor):
    with pytest.raises(ValueError, match="thrust_specific_factor"):
        calculate_base_fuel_consumed(
            route_distance_nm=150.0,
            speed_kt=450.0,
            lift_drag_ratio=14.0,
            thrust_specific_factor=invalid_thrust_specific_factor,
        )


@pytest.mark.parametrize(
    ("field_name", "invalid_value"),
    [
        ("reference_fuel", 0.0),
        ("reference_fuel", -1.0),
        ("reference_fuel", float("inf")),
        ("reference_fuel", float("nan")),
        ("reference_distance_nm", 0.0),
        ("reference_distance_nm", -1.0),
        ("reference_distance_nm", float("inf")),
        ("reference_distance_nm", float("nan")),
        ("reference_thrust_specific_factor", 0.0),
        ("reference_thrust_specific_factor", -1.0),
        ("reference_thrust_specific_factor", float("inf")),
        ("reference_thrust_specific_factor", float("nan")),
        ("reference_speed_kt", 0.0),
        ("reference_speed_kt", -1.0),
        ("reference_speed_kt", float("inf")),
        ("reference_speed_kt", float("nan")),
        ("reference_lift_drag_ratio", 0.0),
        ("reference_lift_drag_ratio", -1.0),
        ("reference_lift_drag_ratio", float("inf")),
        ("reference_lift_drag_ratio", float("nan")),
        ("minimum_ground_speed_kt", 0.0),
        ("minimum_ground_speed_kt", -1.0),
        ("minimum_ground_speed_kt", float("inf")),
        ("minimum_ground_speed_kt", float("nan")),
    ],
)
def test_route_fuel_config_rejects_invalid_reference_values(field_name, invalid_value):
    with pytest.raises(ValueError, match=field_name):
        RouteFuelConfig(**{field_name: invalid_value})


@pytest.mark.parametrize(
    ("field_name", "invalid_value"),
    [
        ("base_fuel_consumed", 0.0),
        ("base_fuel_consumed", float("nan")),
        ("fuel_consumed", 0.0),
        ("fuel_consumed", float("inf")),
        ("ground_speed_kt", -1.0),
        ("wind_factor", 0.0),
        ("lift_drag_ratio", -1.0),
    ],
)
def test_route_fuel_result_rejects_invalid_diagnostic_values(field_name, invalid_value):
    valid_result = {
        "base_fuel_consumed": 1_000.0,
        "fuel_consumed": 1_000.0,
        "ground_speed_kt": 450.0,
        "wind_factor": 1.0,
        "lift_drag_ratio": 14.0,
    }
    valid_result[field_name] = invalid_value

    with pytest.raises(ValueError, match=field_name):
        RouteFuelResult(**valid_result)


def test_route_fuel_accepts_aerodynamic_stochastic_inputs_from_explicit_rng():
    first_rng = np.random.default_rng(2026)
    second_rng = np.random.default_rng(2026)
    lift_drag_ratio = calculate_lift_drag_ratio(25_000.0, 450.0)

    first_result = calculate_route_fuel(
        route_distance_nm=150.0,
        speed_kt=450.0,
        lift_drag_ratio=lift_drag_ratio,
        wind_component_kt=sample_wind_component_kt(first_rng),
        noise_factor=calculate_lognormal_noise_factor(first_rng),
    )
    second_result = calculate_route_fuel(
        route_distance_nm=150.0,
        speed_kt=450.0,
        lift_drag_ratio=lift_drag_ratio,
        wind_component_kt=sample_wind_component_kt(second_rng),
        noise_factor=calculate_lognormal_noise_factor(second_rng),
    )

    assert first_result == second_result
    assert first_result.lift_drag_ratio == pytest.approx(lift_drag_ratio)
    assert first_result.fuel_consumed > 0.0


def test_route_fuel_import_has_no_stdout_stderr_or_filesystem_writes(
    capsys,
    tmp_path,
    monkeypatch,
):
    monkeypatch.chdir(tmp_path)
    sys.modules.pop("sandbox_aero.models.route_fuel", None)

    module = importlib.import_module("sandbox_aero.models.route_fuel")
    captured = capsys.readouterr()

    assert module.__all__ == (
        "DEFAULT_SYNTHETIC_THRUST_SPECIFIC_FACTOR",
        "RouteFuelConfig",
        "RouteFuelResult",
        "calculate_base_fuel_consumed",
        "calculate_ground_speed_kt",
        "calculate_route_fuel",
        "calculate_wind_factor",
    )
    assert captured.out == ""
    assert captured.err == ""
    assert list(tmp_path.iterdir()) == []
