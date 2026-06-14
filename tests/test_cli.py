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
