import pytest

import sandbox_aero.scenarios.route_scenario as route_scenario
from sandbox_aero import scenarios
from sandbox_aero.scenarios import RouteScenarioInput, RouteScenarioResult, run_route_scenario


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
    )
    second_result = RouteScenarioResult(
        scenario_input=scenario_input,
        fuel_consumed=1.0,
        time_of_flight_hours=0.5,
    )

    assert first_result == second_result


def test_route_scenario_is_reproducible_for_same_seed():
    scenario_input = RouteScenarioInput(seed=2026)

    first_result = run_route_scenario(scenario_input)
    second_result = run_route_scenario(scenario_input)

    assert first_result == second_result


def test_default_route_scenario_outputs_positive_metrics():
    result = run_route_scenario(RouteScenarioInput())

    assert result.fuel_consumed > 0
    assert result.time_of_flight_hours > 0


def test_route_scenario_changes_fuel_with_altitude():
    baseline_result = run_route_scenario(
        RouteScenarioInput(altitude_ft=route_scenario.DEFAULT_ALTITUDE_FT)
    )
    higher_altitude_result = run_route_scenario(RouteScenarioInput(altitude_ft=30_000.0))

    assert higher_altitude_result.fuel_consumed > 0
    assert higher_altitude_result.fuel_consumed != baseline_result.fuel_consumed


def test_route_scenario_changes_fuel_and_time_with_speed():
    baseline_result = run_route_scenario(
        RouteScenarioInput(speed_kt=route_scenario.DEFAULT_SPEED_KT)
    )
    faster_result = run_route_scenario(RouteScenarioInput(speed_kt=470.0))

    assert faster_result.fuel_consumed > 0
    assert faster_result.fuel_consumed != baseline_result.fuel_consumed
    assert faster_result.time_of_flight_hours != baseline_result.time_of_flight_hours
    assert faster_result.time_of_flight_hours == pytest.approx(
        faster_result.scenario_input.route_distance_nm / faster_result.scenario_input.speed_kt
    )
    assert faster_result.time_of_flight_hours < baseline_result.time_of_flight_hours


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
    with pytest.raises(ValueError, match=field_name):
        RouteScenarioInput(**{field_name: invalid_value})


def test_route_scenario_call_path_does_not_write_files(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    result = run_route_scenario(RouteScenarioInput())

    assert result.scenario_input.scenario_label == "synthetic-route-smoke"
    assert list(tmp_path.iterdir()) == []
