import importlib
import sys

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
