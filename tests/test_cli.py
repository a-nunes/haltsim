import pytest

from sandbox_aero.cli import main


def test_cli_shows_version(capsys):
    assert main(["--version"]) == 0
    assert capsys.readouterr().out.strip() == "sandbox-aero 0.1.0"


def test_cli_without_command_lists_current_commands(capsys):
    assert main([]) == 0
    help_text = capsys.readouterr().out
    for command in ("run-online-campaign", "generate-campaign-plans", "inspect-campaign-plan"):
        assert command in help_text


@pytest.mark.parametrize(
    "removed",
    [
        "smoke-scenario",
        "preview-sampling-plan",
        "run-batch-execution",
        "compare-stopping",
        "compare-reference",
        "build-article-package",
    ],
)
def test_cli_rejects_removed_legacy_commands(removed):
    with pytest.raises(SystemExit) as error:
        main([removed])
    assert error.value.code == 2
