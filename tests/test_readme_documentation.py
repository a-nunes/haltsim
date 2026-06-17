import shlex
from pathlib import Path

import pandas as pd

from sandbox_aero.cli import main
from sandbox_aero.experiments import FINAL_COMPARISON_COLUMNS
from sandbox_aero.experiments.stopping_comparison import (
    REFERENCE_COMPARISON_COLUMNS as STOPPING_REFERENCE_COMPARISON_COLUMNS,
)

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
EXPECTED_SMOKE_ARGS = ["smoke-scenario"]
MODEL_DIAGNOSTIC_FIELDS = (
    "wind_component_kt",
    "noise_factor",
    "base_fuel_consumed",
    "ground_speed_kt",
    "lift_drag_ratio",
)
SMOKE_DIAGNOSTIC_FIELDS = (
    "wind_component_kt",
    "noise_factor",
    "ground_speed_kt",
    "lift_drag_ratio",
)


def read_readme() -> str:
    return README_PATH.read_text(encoding="utf-8")


def documented_cli_args(command_name: str) -> list[list[str]]:
    commands = []
    command_prefix = f"rtk uv run sandbox-aero {command_name}"
    for line in read_readme().splitlines():
        stripped_line = line.strip()
        if not stripped_line.startswith(command_prefix):
            continue

        tokens = shlex.split(stripped_line)
        assert tokens[: len(DOCUMENTED_COMMAND_PREFIX)] == DOCUMENTED_COMMAND_PREFIX
        commands.append(tokens[len(DOCUMENTED_COMMAND_PREFIX) :])

    return commands


def documented_compare_stopping_args() -> list[list[str]]:
    return documented_cli_args("compare-stopping")


def documented_smoke_scenario_args() -> list[list[str]]:
    return documented_cli_args("smoke-scenario")


def assert_compare_stopping_output(stdout: str) -> None:
    for marker in (
        "sampling_method",
        "evaluation_mode",
        "stopping_method",
        "final_state",
        "stop_reason",
    ):
        assert marker in stdout


def assert_smoke_scenario_output(stdout: str) -> None:
    for marker in (
        "Sandbox Aero reduced route-model smoke: SUCCESS",
        "synthetic-route-model-v1",
        "fuel_consumed",
        "time_of_flight_hours",
        "Diagnostics:",
        *SMOKE_DIAGNOSTIC_FIELDS,
        "not ASA",
        "not real AsaPy",
        "not a high-fidelity aeronautical simulator",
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


def test_readme_documents_hardened_model_wording_and_diagnostics():
    readme = read_readme()

    assert "modelo reduzido, normalizado, sintético e inspirado em Breguet" in readme
    assert "sem reivindicar fidelidade aeronáutica validada" in readme
    assert documented_smoke_scenario_args() == [EXPECTED_SMOKE_ARGS]
    assert "synthetic-route-model-v1" in readme
    assert "não é validação de um simulador aeronáutico" in readme
    for field in MODEL_DIAGNOSTIC_FIELDS:
        assert field in readme


def test_readme_avoids_positive_high_fidelity_and_integration_claims():
    lowercase_readme = read_readme().lower()

    for forbidden_claim in (
        "simulador aeronáutico validado",
        "simulador de aeronave validado",
        "modelo físico realista de aeronave",
        "validated aircraft simulator",
        "realistic physical aircraft model",
        "bada implementation",
        "integração com asa implementada",
        "integração com asapy real implementada",
        "asa integration",
        "real asapy integration",
    ):
        assert forbidden_claim not in lowercase_readme


def test_readme_documented_smoke_scenario_command_runs(capsys, monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    smoke_args = documented_smoke_scenario_args()[0]

    exit_code = main(smoke_args)

    captured = capsys.readouterr()

    assert smoke_args == EXPECTED_SMOKE_ARGS
    assert exit_code == 0
    assert captured.err == ""
    assert_smoke_scenario_output(captured.out)
    assert list(tmp_path.iterdir()) == []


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
    assert STOPPING_REFERENCE_COMPARISON_COLUMNS.isdisjoint(csv_frame.columns)
    assert "batch_id" not in csv_frame.columns
