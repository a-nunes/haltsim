import importlib
import sys

import pytest

from sandbox_aero.cli import main


def test_cli_shows_version(capsys):
    exit_code = main(["--version"])

    captured = capsys.readouterr()

    assert exit_code == 0
    assert captured.out.strip() == "sandbox-aero 0.1.0"


def test_cli_reports_initial_status(capsys):
    exit_code = main([])

    captured = capsys.readouterr()

    assert exit_code == 0
    assert "Sandbox Aero inicializado" in captured.out
    assert "outputs" in captured.out


def test_cli_path_can_import_public_scenario_api_without_side_effects(
    capsys, tmp_path, monkeypatch
):
    monkeypatch.chdir(tmp_path)
    sys.modules.pop("sandbox_aero.scenarios", None)

    scenario_package = importlib.import_module("sandbox_aero.scenarios")
    import_output = capsys.readouterr()
    exit_code = main([])
    cli_output = capsys.readouterr()

    assert scenario_package.__all__ == (
        "RouteScenarioInput",
        "RouteScenarioResult",
        "run_route_scenario",
    )
    assert import_output.out == ""
    assert import_output.err == ""
    assert list(tmp_path.iterdir()) == []
    assert exit_code == 0
    assert "Sandbox Aero inicializado" in cli_output.out


def test_cli_future_sampling_preview_can_import_public_api_without_side_effects(
    capsys, tmp_path, monkeypatch
):
    monkeypatch.chdir(tmp_path)
    sys.modules.pop("sandbox_aero.sampling", None)
    sys.modules.pop("sandbox_aero.sampling.plans", None)

    sampling_package = importlib.import_module("sandbox_aero.sampling")
    import_output = capsys.readouterr()
    exit_code = main([])
    cli_output = capsys.readouterr()

    assert sampling_package.__all__ == (
        "SamplingPlanConfig",
        "SamplingRange",
        "generate_sampling_plan",
    )
    assert import_output.out == ""
    assert import_output.err == ""
    assert list(tmp_path.iterdir()) == []
    assert exit_code == 0
    assert "Sandbox Aero inicializado" in cli_output.out


def test_cli_runs_smoke_scenario(capsys, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    exit_code = main(["smoke-scenario"])

    captured = capsys.readouterr()

    assert exit_code == 0
    assert captured.err == ""
    assert list(tmp_path.iterdir()) == []
    assert "Sandbox Aero smoke scenario: SUCCESS" in captured.out
    assert "label: synthetic-route-smoke" in captured.out
    assert "kind: simplified synthetic route-economic bench" in captured.out
    assert "route_distance_nm" in captured.out
    assert "altitude_ft" in captured.out
    assert "speed_kt" in captured.out
    assert "seed" in captured.out
    assert "fuel_consumed" in captured.out
    assert "time_of_flight_hours" in captured.out
    assert "synthetic_units" in captured.out
    assert "smoke-level synthetic metric" in captured.out
    assert "not ASA" in captured.out
    assert "not AsaPy" in captured.out
    assert "not a high-fidelity aeronautical simulator" in captured.out


def test_cli_smoke_scenario_accepts_overrides(capsys):
    exit_code = main(
        [
            "smoke-scenario",
            "--altitude-ft",
            "30000",
            "--speed-kt",
            "470",
            "--seed",
            "7",
        ]
    )

    captured = capsys.readouterr()

    assert exit_code == 0
    assert "altitude_ft: 30000.0" in captured.out
    assert "speed_kt: 470.0" in captured.out
    assert "seed: 7" in captured.out


@pytest.mark.parametrize(
    ("argument_name", "field_name"),
    [
        ("--route-distance-nm", "route_distance_nm"),
        ("--altitude-ft", "altitude_ft"),
        ("--speed-kt", "speed_kt"),
    ],
)
def test_cli_smoke_scenario_rejects_non_positive_inputs(argument_name, field_name, capsys):
    with pytest.raises(SystemExit) as exc_info:
        main(["smoke-scenario", argument_name, "0"])

    captured = capsys.readouterr()

    assert exc_info.value.code == 2
    assert captured.out == ""
    assert f"{field_name} must be positive" in captured.err
    assert "usage: sandbox-aero" in captured.err
