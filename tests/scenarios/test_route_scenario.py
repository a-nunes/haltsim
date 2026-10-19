from math import isfinite

import numpy as np
import pytest

import sandbox_aero.scenarios.route_scenario as route_scenario
from sandbox_aero import scenarios
from sandbox_aero.scenarios import RouteScenarioInput, RouteScenarioResult, run_route_scenario


def assert_positive_route_metrics(result):
    assert result.fuel_consumed > 0
    assert result.time_of_flight_hours > 0
    assert result.noise_factor > 0
    assert result.base_fuel_consumed > 0
    assert result.ground_speed_kt > 0
    assert result.lift_drag_ratio > 0


def assert_finite_route_diagnostics(result):
    assert isfinite(result.wind_component_kt)
    assert isfinite(result.noise_factor)
    assert isfinite(result.base_fuel_consumed)
    assert isfinite(result.ground_speed_kt)
    assert isfinite(result.lift_drag_ratio)


def test_scenarios_package_exports_minimal_public_api():
    assert scenarios.__all__ == (
        "RouteScenarioInput",
        "RouteScenarioResult",
        "run_route_scenario",
    )
    assert RouteScenarioInput is route_scenario.RouteScenarioInput
    assert RouteScenarioResult is route_scenario.RouteScenarioResult
    assert run_route_scenario is route_scenario.run_route_scenario


def test_public_route_scenario_result_supports_equality():
    scenario_input = RouteScenarioInput(seed=2026)

    first_result = RouteScenarioResult(
        scenario_input=scenario_input,
        fuel_consumed=1.0,
        time_of_flight_hours=0.5,
        wind_component_kt=0.0,
        noise_factor=1.0,
        base_fuel_consumed=1.0,
        ground_speed_kt=450.0,
        lift_drag_ratio=14.0,
    )
    second_result = RouteScenarioResult(
        scenario_input=scenario_input,
        fuel_consumed=1.0,
        time_of_flight_hours=0.5,
        wind_component_kt=0.0,
        noise_factor=1.0,
        base_fuel_consumed=1.0,
        ground_speed_kt=450.0,
        lift_drag_ratio=14.0,
    )

    assert first_result == second_result


def test_route_scenario_is_reproducible_for_same_seed():
    scenario_input = RouteScenarioInput(
        route_distance_nm=150.0,
        altitude_ft=25_000.0,
        speed_kt=450.0,
        seed=2026,
    )

    first_result = run_route_scenario(scenario_input)
    second_result = run_route_scenario(scenario_input)

    assert first_result == second_result


def test_route_scenario_preserves_historical_seeded_point():
    scenario_input = RouteScenarioInput(
        route_distance_nm=150.0, altitude_ft=25_000.0, speed_kt=450.0, seed=2026
    )

    result = run_route_scenario(scenario_input)

    # Characterization at 097c0a9 protects formulas and wind/noise draw order.
    assert result.scenario_input == scenario_input
    assert (
        result.fuel_consumed,
        result.time_of_flight_hours,
        result.wind_component_kt,
        result.noise_factor,
        result.base_fuel_consumed,
        result.ground_speed_kt,
        result.lift_drag_ratio,
    ) == pytest.approx(
        (
            1025.6929268561228,
            0.3455126142125573,
            -15.862449503157983,
            1.006790087324668,
            982.8636363636363,
            434.13755049684204,
            14.244091939138881,
        ),
        rel=1e-12,
        abs=1e-12,
    )


def test_route_scenario_outputs_positive_metrics_and_diagnostics():
    result = run_route_scenario(RouteScenarioInput())

    assert_positive_route_metrics(result)
    assert_finite_route_diagnostics(result)
    assert result.scenario_input.scenario_label == route_scenario.DEFAULT_SCENARIO_LABEL
    assert result.time_of_flight_hours == pytest.approx(
        result.scenario_input.route_distance_nm / result.ground_speed_kt
    )


def test_route_scenario_result_exposes_required_diagnostic_fields():
    result = run_route_scenario(RouteScenarioInput())

    for field_name in (
        "fuel_consumed",
        "time_of_flight_hours",
        "wind_component_kt",
        "noise_factor",
        "base_fuel_consumed",
        "ground_speed_kt",
        "lift_drag_ratio",
    ):
        assert hasattr(result, field_name)


def test_different_seeds_change_wind_noise_and_fuel_while_outputs_stay_valid():
    first_result = run_route_scenario(RouteScenarioInput(seed=2026))
    second_result = run_route_scenario(RouteScenarioInput(seed=2027))

    assert_positive_route_metrics(first_result)
    assert_positive_route_metrics(second_result)
    assert first_result.wind_component_kt != second_result.wind_component_kt
    assert first_result.noise_factor != second_result.noise_factor
    assert first_result.fuel_consumed != second_result.fuel_consumed


def test_route_scenario_changes_with_altitude():
    baseline_input = RouteScenarioInput()
    higher_altitude_input = RouteScenarioInput(altitude_ft=baseline_input.altitude_ft + 5_000.0)

    baseline_result = run_route_scenario(baseline_input)
    higher_altitude_result = run_route_scenario(higher_altitude_input)

    assert_positive_route_metrics(baseline_result)
    assert_positive_route_metrics(higher_altitude_result)
    assert higher_altitude_result.fuel_consumed != baseline_result.fuel_consumed
    assert higher_altitude_result.lift_drag_ratio != baseline_result.lift_drag_ratio


def test_route_scenario_changes_with_speed_and_uses_ground_speed_for_time_of_flight():
    baseline_input = RouteScenarioInput()
    faster_input = RouteScenarioInput(speed_kt=baseline_input.speed_kt + 20.0)

    baseline_result = run_route_scenario(baseline_input)
    faster_result = run_route_scenario(faster_input)

    assert_positive_route_metrics(baseline_result)
    assert_positive_route_metrics(faster_result)
    assert faster_result.fuel_consumed != baseline_result.fuel_consumed
    assert faster_result.time_of_flight_hours != baseline_result.time_of_flight_hours
    assert faster_result.time_of_flight_hours == pytest.approx(
        faster_input.route_distance_nm / faster_result.ground_speed_kt
    )


@pytest.mark.parametrize(
    ("field_name", "invalid_value"),
    [
        ("route_distance_nm", 0.0),
        ("route_distance_nm", -1.0),
        ("altitude_ft", 0.0),
        ("altitude_ft", -1.0),
        ("speed_kt", 0.0),
        ("speed_kt", -1.0),
    ],
)
def test_route_scenario_rejects_non_positive_inputs(field_name, invalid_value):
    with pytest.raises(ValueError, match=f"{field_name}.*positive"):
        RouteScenarioInput(**{field_name: invalid_value})


@pytest.mark.parametrize(
    ("field_name", "invalid_value"),
    [
        ("route_distance_nm", float("inf")),
        ("route_distance_nm", float("nan")),
        ("altitude_ft", float("inf")),
        ("altitude_ft", float("nan")),
        ("speed_kt", float("inf")),
        ("speed_kt", float("nan")),
    ],
)
def test_route_scenario_rejects_non_finite_inputs(field_name, invalid_value):
    with pytest.raises(ValueError, match=f"{field_name}.*finite"):
        RouteScenarioInput(**{field_name: invalid_value})


def test_route_scenario_call_path_does_not_write_files(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    result = run_route_scenario(RouteScenarioInput())

    assert result.scenario_input.scenario_label == "synthetic-route-model-v1"
    assert list(tmp_path.iterdir()) == []


def test_small_seeded_input_set_varies_fuel_wind_and_noise_diagnostics():
    inputs = [
        RouteScenarioInput(altitude_ft=12_000.0, speed_kt=380.0, seed=101),
        RouteScenarioInput(altitude_ft=18_000.0, speed_kt=420.0, seed=102),
        RouteScenarioInput(altitude_ft=25_000.0, speed_kt=450.0, seed=103),
        RouteScenarioInput(altitude_ft=30_000.0, speed_kt=480.0, seed=104),
        RouteScenarioInput(altitude_ft=34_000.0, speed_kt=520.0, seed=105),
    ]

    results = [run_route_scenario(scenario_input) for scenario_input in inputs]

    assert np.std([result.fuel_consumed for result in results]) > 0.0
    assert len({result.wind_component_kt for result in results}) > 1
    assert len({result.noise_factor for result in results}) > 1
