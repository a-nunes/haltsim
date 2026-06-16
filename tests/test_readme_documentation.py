import shlex
from pathlib import Path

import pandas as pd

from sandbox_aero.cli import main
from sandbox_aero.experiments import FINAL_COMPARISON_COLUMNS, REFERENCE_COMPARISON_COLUMNS

README_PATH = Path(__file__).resolve().parents[1] / "README.md"
DOCUMENTED_COMMAND_PREFIX = ["rtk", "uv", "run", "sandbox-aero"]
EXPECTED_NO_CSV_ARGS = [
    "compare-stopping",
    "--sample-count",
    "1000",
    "--batch-size",
    "50",
    "--seed",
    "2026",
]
EXPECTED_CSV_ARGS = [
    *EXPECTED_NO_CSV_ARGS,
    "--output-csv",
    "outputs/stopping_comparison.csv",
]


def read_readme() -> str:
    return README_PATH.read_text(encoding="utf-8")


def documented_compare_stopping_args() -> list[list[str]]:
    commands = []
    for line in read_readme().splitlines():
        stripped_line = line.strip()
        if not stripped_line.startswith("rtk uv run sandbox-aero compare-stopping"):
            continue

        tokens = shlex.split(stripped_line)
        assert tokens[: len(DOCUMENTED_COMMAND_PREFIX)] == DOCUMENTED_COMMAND_PREFIX
        commands.append(tokens[len(DOCUMENTED_COMMAND_PREFIX) :])

    return commands


def assert_compare_stopping_output(stdout: str) -> None:
    for marker in (
        "sampling_method",
        "evaluation_mode",
        "stopping_method",
        "final_state",
        "stop_reason",
    ):
        assert marker in stdout


def test_readme_documents_compare_stopping_commands_defaults_and_csv_opt_in():
    readme = read_readme()

    assert documented_compare_stopping_args() == [EXPECTED_NO_CSV_ARGS, EXPECTED_CSV_ARGS]
    assert (
        "Por padrão, o comando MVP cruza os métodos de amostragem LHS e Monte Carlo (`mc`)"
        in readme
    )
    for stopping_method in (
        "fixed_budget",
        "naive_fwci",
        "confirmed_fwci",
        "asapy_relative_change",
    ):
        assert stopping_method in readme
    assert "A escrita de CSV é opt-in explícito por `--output-csv`" in readme
    assert "grava somente a tabela final de comparação" in readme


def test_readme_documents_safe_scope_and_interpretation_boundaries():
    readme = read_readme()

    assert "`fixed_budget` é baseline de custo" in readme
    assert "`naive_fwci` é baseline first-hit" in readme
    assert "não é garantia de cobertura sequencial" in readme
    assert "`confirmed_fwci` é o critério operacional inicial recomendado" in readme
    assert "`asapy_relative_change` é uma heurística baseline inspirada em AsaPy" in readme
    assert "não integra AsaPy real" in readme
    assert "`asapy_threshold` não mede a mesma coisa que `relative_epsilon`" in readme
    assert "`n_max_reached` significa que o orçamento máximo configurado foi atingido" in readme
    assert "isso não é convergência" in readme
    assert "Esta slice compara comportamento de stopping" in readme
    assert (
        "não calcula referência empírica, `N_ref`, erro contra referência, redução de custo"
        in readme
    )
    assert (
        "distância da melhor região, figuras, manifestos, relatórios prontos para artigo" in readme
    )
    assert "integração ASA/AsaPy real nem simulação aeronáutica de alta fidelidade" in readme


def test_readme_documented_compare_stopping_command_runs_without_csv(
    capsys,
    monkeypatch,
    tmp_path,
):
    monkeypatch.chdir(tmp_path)
    no_csv_args = documented_compare_stopping_args()[0]

    exit_code = main(no_csv_args)

    captured = capsys.readouterr()

    assert no_csv_args == EXPECTED_NO_CSV_ARGS
    assert exit_code == 0
    assert captured.err == ""
    assert_compare_stopping_output(captured.out)
    assert list(tmp_path.iterdir()) == []


def test_readme_documented_compare_stopping_csv_command_runs_with_temporary_output(
    capsys,
    monkeypatch,
    tmp_path,
):
    monkeypatch.chdir(tmp_path)
    outputs_dir = tmp_path / "outputs"
    outputs_dir.mkdir()
    csv_args = documented_compare_stopping_args()[1]

    exit_code = main(csv_args)

    captured = capsys.readouterr()
    csv_path = outputs_dir / "stopping_comparison.csv"
    csv_frame = pd.read_csv(csv_path)

    assert csv_args == EXPECTED_CSV_ARGS
    assert exit_code == 0
    assert captured.err == ""
    assert_compare_stopping_output(captured.out)
    assert sorted(path.name for path in outputs_dir.iterdir()) == ["stopping_comparison.csv"]
    assert list(csv_frame.columns) == list(FINAL_COMPARISON_COLUMNS)
    assert REFERENCE_COMPARISON_COLUMNS.isdisjoint(csv_frame.columns)
    assert "batch_id" not in csv_frame.columns
