import importlib
import json
import sys
from math import isfinite

import pandas as pd
import pytest

import sandbox_aero.cli as cli
from sandbox_aero.cli import main
from sandbox_aero.experiments.batch_execution import (
    BATCH_PROGRESS_COLUMNS,
    SAMPLE_RESULT_COLUMNS,
    BatchExecutionEvidence,
)
from sandbox_aero.experiments.reference_comparison import (
    REFERENCE_COMPARISON_COLUMNS,
    REFERENCE_SUMMARY_COLUMNS,
    ReferenceComparisonResult,
)
from sandbox_aero.experiments.stopping_comparison import (
    FINAL_COMPARISON_COLUMNS,
    StoppingComparisonResult,
)
from sandbox_aero.experiments.stopping_comparison import (
    REFERENCE_COMPARISON_COLUMNS as STOPPING_REFERENCE_COMPARISON_COLUMNS,
)
from sandbox_aero.reporting.contracts import REQUIRED_ARTIFACT_RELATIVE_PATHS, ArticlePackageResult

EXPECTED_SAMPLING_HEADERS = (
    "sampling_method",
    "sample_id",
    "altitude_ft",
    "speed_kt",
    "seed",
)
SMOKE_SCENARIO_OUTPUT_MARKERS = (
    "Sandbox Aero reduced route-model smoke: SUCCESS",
    "fuel_consumed",
    "time_of_flight_hours",
    "wind_component_kt",
    "noise_factor",
    "ground_speed_kt",
    "lift_drag_ratio",
)
BATCH_SAMPLE_RESULT_HEADERS = tuple(SAMPLE_RESULT_COLUMNS)
BATCH_PROGRESS_HEADERS = tuple(BATCH_PROGRESS_COLUMNS)
FORBIDDEN_BATCH_OUTPUT_MARKERS = (
    "fwci",
    "confidence_interval",
    "confidence interval",
    "relative_half_width",
    "relative_change",
    "confirmation_count",
    "stop_reason",
    "stop reason",
    "reference_error",
    "reference error",
    "n_max_reached",
)
COMPARISON_REQUIRED_HEADERS = (
    "sampling_method",
    "evaluation_mode",
    "stopping_method",
    "final_state",
    "stop_reason",
)
COMPARISON_FORBIDDEN_CLAIMS = (
    "not asa",
    "real asapy",
    "not asapy",
    "high-fidelity",
    "coverage guarantee",
    "nominal coverage",
    "reference accuracy",
    "reference-based accuracy",
)
REFERENCE_OUTPUT_REQUIRED_HEADERS = (
    "reference_id",
    "reference_mode",
    "reference_kind",
    "reference_sampling_method",
    "n_ref",
    "reference_mean_fuel_consumed",
    "reference_error",
    "cost_reduction",
)
REFERENCE_FORBIDDEN_CLAIMS = (
    "winner",
    "winning",
    "best method",
    "recommended method",
    "composite score",
    "ground truth",
    "ground_truth",
    "true optimum",
    "true_optimum",
    "validated aircraft",
    "asa claim",
    "real asapy",
)
ARTICLE_PACKAGE_FORBIDDEN_CLAIMS = (
    "winner",
    "best-method",
    "best method",
    "ground-truth",
    "ground truth",
    "validated-aircraft",
    "validated aircraft",
    "high-fidelity",
    "real-asapy",
    "real asapy",
    "external-publication",
    "external publication",
)


def make_final_comparison_table() -> pd.DataFrame:
    rows = [
        {
            "sampling_method": "lhs",
            "evaluation_mode": "replay",
            "stopping_method": "fixed_budget",
            "method_role": "baseline",
            "final_state": "stopped",
            "stop_reason": "fixed_budget_consumed",
            "samples_used": 6,
            "batches_used": 2,
            "final_mean_estimate": 100.0,
            "ci_lower": 95.0,
            "ci_upper": 105.0,
            "ci_half_width": 5.0,
            "relative_half_width": 0.05,
            "relative_change": 0.01,
            "confirmation_count": 0,
            "confidence_level": 0.95,
            "relative_epsilon": 0.02,
            "asapy_threshold": 0.02,
            "n_min": 3,
            "n_max": 6,
            "k_confirm": 2,
        }
    ]
    return pd.DataFrame(rows, columns=FINAL_COMPARISON_COLUMNS)


def make_reference_comparison_result() -> ReferenceComparisonResult:
    reference_summary = pd.DataFrame(
        [
            {
                "reference_id": "empirical_lhs_n12_seed3026",
                "reference_mode": "smoke",
                "reference_kind": "empirical_high_sampling_approximation",
                "reference_sampling_method": "lhs",
                "n_ref": 12,
                "reference_seed": 3026,
                "altitude_min_ft": 10_000.0,
                "altitude_max_ft": 35_000.0,
                "speed_min_kt": 350.0,
                "speed_max_kt": 550.0,
                "reference_mean_fuel_consumed": 99.0,
                "reference_min_fuel_consumed": 88.0,
                "reference_best_sample_id": 4,
                "reference_best_altitude_ft": 24_000.0,
                "reference_best_speed_kt": 430.0,
            }
        ],
        columns=REFERENCE_SUMMARY_COLUMNS,
    )
    comparison_row = {
        **make_final_comparison_table().iloc[0].to_dict(),
        "reference_id": "empirical_lhs_n12_seed3026",
        "reference_mode": "smoke",
        "reference_kind": "empirical_high_sampling_approximation",
        "reference_sampling_method": "lhs",
        "n_ref": 12,
        "campaign_mean_fuel_consumed": 100.0,
        "reference_mean_fuel_consumed": 99.0,
        "reference_error": 1.0,
        "reference_absolute_error": 1.0,
        "campaign_min_fuel_consumed": 89.0,
        "reference_min_fuel_consumed": 88.0,
        "minimum_fuel_error": 1.0,
        "minimum_fuel_absolute_error": 1.0,
        "campaign_best_altitude_ft": 25_000.0,
        "campaign_best_speed_kt": 425.0,
        "reference_best_altitude_ft": 24_000.0,
        "reference_best_speed_kt": 430.0,
        "best_region_distance": 0.1,
        "cost_reduction": 0.5,
    }
    reference_comparison = pd.DataFrame(
        [comparison_row],
        columns=REFERENCE_COMPARISON_COLUMNS,
    )
    return ReferenceComparisonResult(
        reference_summary=reference_summary,
        reference_comparison=reference_comparison,
    )


def make_article_package_result(output_root, *, run_id="cli_smoke") -> ArticlePackageResult:
    package_dir = output_root / run_id
    return ArticlePackageResult(
        package_dir=package_dir,
        manifest_path=package_dir / "manifest.json",
        crosswalk_path=package_dir / "crosswalk.csv",
        data_paths=(
            package_dir / "data" / "reference_summary.csv",
            package_dir / "data" / "reference_comparison.csv",
        ),
        table_paths=(
            package_dir / "tables" / "table_1_experimental_configuration.csv",
            package_dir / "tables" / "table_2_method_comparison.csv",
        ),
        figure_paths=(
            package_dir / "figures" / "figure_1_conceptual_scenario.pdf",
            package_dir / "figures" / "figure_2_experimental_cycle.pdf",
            package_dir / "figures" / "figure_3_primary_result.pdf",
        ),
    )


def assert_sampling_preview_output(stdout: str, sampling_method: str) -> None:
    for header in EXPECTED_SAMPLING_HEADERS:
        assert header in stdout
    assert sampling_method in stdout
    for marker in SMOKE_SCENARIO_OUTPUT_MARKERS:
        assert marker not in stdout


def assert_batch_execution_output(stdout: str, sampling_method: str) -> None:
    assert "Sample results" in stdout
    assert "Batch progress" in stdout
    for header in BATCH_SAMPLE_RESULT_HEADERS:
        assert header in stdout
    for header in BATCH_PROGRESS_HEADERS:
        assert header in stdout
    for diagnostic_header in (
        "wind_component_kt",
        "noise_factor",
        "base_fuel_consumed",
        "ground_speed_kt",
        "lift_drag_ratio",
    ):
        assert diagnostic_header in stdout
    assert sampling_method in stdout
    lowercase_stdout = stdout.lower()
    for marker in FORBIDDEN_BATCH_OUTPUT_MARKERS:
        assert marker not in lowercase_stdout


def _parse_cli_key_values(stdout: str) -> dict[str, float]:
    values: dict[str, float] = {}
    for line in stdout.splitlines():
        key_text, separator, value_text = line.strip().partition(":")
        if not separator:
            continue
        try:
            values[key_text] = float(value_text.strip().split()[0])
        except (IndexError, ValueError):
            continue
    return values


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


def test_cli_preview_sampling_plan_delegates_to_domain_api(capsys, monkeypatch):
    config_calls = []
    range_calls = []
    generated_configs = []

    def fake_sampling_range(lower, upper):
        range_value = ("range", lower, upper)
        range_calls.append(range_value)
        return range_value

    def fake_sampling_plan_config(**kwargs):
        config_calls.append(kwargs)
        return {"config": kwargs}

    def fake_generate_sampling_plan(config):
        generated_configs.append(config)
        return pd.DataFrame(
            {
                "sampling_method": [config["config"]["sampling_method"]],
                "sample_id": [1],
                "altitude_ft": [12_500.0],
                "speed_kt": [425.0],
                "seed": [123],
            }
        )

    monkeypatch.setattr(cli, "SamplingRange", fake_sampling_range)
    monkeypatch.setattr(cli, "SamplingPlanConfig", fake_sampling_plan_config)
    monkeypatch.setattr(cli, "generate_sampling_plan", fake_generate_sampling_plan)

    exit_code = main(
        [
            "preview-sampling-plan",
            "--method",
            "lhs",
            "--sample-count",
            "2",
            "--seed",
            "11",
            "--altitude-min-ft",
            "12000",
            "--altitude-max-ft",
            "18000",
            "--speed-min-kt",
            "400",
            "--speed-max-kt",
            "480",
        ]
    )

    captured = capsys.readouterr()

    assert exit_code == 0
    assert captured.err == ""
    assert range_calls == [("range", 12_000.0, 18_000.0), ("range", 400.0, 480.0)]
    assert config_calls == [
        {
            "sampling_method": "lhs",
            "sample_count": 2,
            "seed": 11,
            "altitude_range": ("range", 12_000.0, 18_000.0),
            "speed_range": ("range", 400.0, 480.0),
        }
    ]
    assert generated_configs == [{"config": config_calls[0]}]
    assert "sampling_method" in captured.out
    assert "altitude_ft" in captured.out
    assert "lhs" in captured.out


def test_cli_preview_sampling_plan_converts_domain_errors_to_parser_errors(capsys, monkeypatch):
    def fake_sampling_plan_config(**_kwargs):
        raise ValueError("domain rejected")

    monkeypatch.setattr(cli, "SamplingPlanConfig", fake_sampling_plan_config)

    with pytest.raises(SystemExit) as exc_info:
        main(
            [
                "preview-sampling-plan",
                "--method",
                "lhs",
                "--sample-count",
                "3",
                "--seed",
                "2026",
            ]
        )

    captured = capsys.readouterr()

    assert exc_info.value.code == 2
    assert captured.out == ""
    assert "domain rejected" in captured.err
    assert "usage: sandbox-aero" in captured.err


@pytest.mark.parametrize("sampling_method", ["lhs", "mc"])
def test_cli_preview_sampling_plan_prints_required_headers_for_supported_methods(
    sampling_method,
    capsys,
):
    exit_code = main(
        [
            "preview-sampling-plan",
            "--method",
            sampling_method,
            "--sample-count",
            "5",
            "--seed",
            "2026",
        ]
    )

    captured = capsys.readouterr()

    assert exit_code == 0
    assert captured.err == ""
    assert_sampling_preview_output(captured.out, sampling_method)


def test_cli_preview_sampling_plan_has_no_filesystem_or_scenario_side_effects(
    capsys,
    tmp_path,
    monkeypatch,
):
    monkeypatch.chdir(tmp_path)

    def fail_if_scenario_runs(*_args, **_kwargs):
        raise AssertionError("preview-sampling-plan must not run scenarios")

    monkeypatch.setattr(cli, "run_route_scenario", fail_if_scenario_runs)

    exit_code = main(
        [
            "preview-sampling-plan",
            "--method",
            "lhs",
            "--sample-count",
            "5",
            "--seed",
            "2026",
        ]
    )

    captured = capsys.readouterr()

    assert exit_code == 0
    assert captured.err == ""
    assert_sampling_preview_output(captured.out, "lhs")
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize("sampling_method", ["lhs", "mc"])
def test_cli_run_batch_execution_accepts_valid_arguments_for_supported_methods(
    sampling_method,
    capsys,
):
    exit_code = main(
        [
            "run-batch-execution",
            "--method",
            sampling_method,
            "--sample-count",
            "5",
            "--batch-size",
            "2",
            "--seed",
            "2026",
        ]
    )

    captured = capsys.readouterr()

    assert exit_code == 0
    assert captured.err == ""
    assert_batch_execution_output(captured.out, sampling_method)


def test_cli_run_batch_execution_delegates_to_public_domain_apis(capsys, monkeypatch):
    config_calls = []
    range_calls = []
    generated_configs = []
    batch_config_calls = []
    executed_calls = []
    generated_plan = pd.DataFrame(
        {
            "sampling_method": ["lhs", "lhs"],
            "sample_id": [1, 2],
            "altitude_ft": [12_500.0, 15_000.0],
            "speed_kt": [425.0, 450.0],
            "seed": [123, 124],
        }
    )

    def fake_sampling_range(lower, upper):
        range_value = ("range", lower, upper)
        range_calls.append(range_value)
        return range_value

    def fake_sampling_plan_config(**kwargs):
        config_calls.append(kwargs)
        return {"config": kwargs}

    def fake_generate_sampling_plan(config):
        generated_configs.append(config)
        return generated_plan

    def fake_batch_execution_config(**kwargs):
        batch_config_calls.append(kwargs)
        return {"batch_config": kwargs}

    def fake_execute_sampling_plan_in_batches(plan, config):
        executed_calls.append((plan, config))
        return BatchExecutionEvidence(
            sample_results=pd.DataFrame(
                {
                    "sampling_method": ["lhs", "lhs"],
                    "batch_id": [1, 1],
                    "sample_id": [1, 2],
                    "seed": [123, 124],
                    "altitude_ft": [12_500.0, 15_000.0],
                    "speed_kt": [425.0, 450.0],
                    "fuel_consumed": [1000.0, 1100.0],
                    "time_of_flight": [1.5, 1.6],
                    "wind_component_kt": [10.0, -5.0],
                    "noise_factor": [1.01, 0.99],
                    "base_fuel_consumed": [990.0, 1115.0],
                    "ground_speed_kt": [435.0, 445.0],
                    "lift_drag_ratio": [14.5, 15.0],
                },
                columns=SAMPLE_RESULT_COLUMNS,
            ),
            batch_progress=pd.DataFrame(
                {
                    "batch_id": [1],
                    "planned_sample_count": [2],
                    "executed_sample_count": [2],
                    "cumulative_executed_sample_count": [2],
                    "status": ["completed"],
                }
            ),
        )

    monkeypatch.setattr(cli, "SamplingRange", fake_sampling_range)
    monkeypatch.setattr(cli, "SamplingPlanConfig", fake_sampling_plan_config)
    monkeypatch.setattr(cli, "generate_sampling_plan", fake_generate_sampling_plan)
    monkeypatch.setattr(cli, "BatchExecutionConfig", fake_batch_execution_config)
    monkeypatch.setattr(
        cli,
        "execute_sampling_plan_in_batches",
        fake_execute_sampling_plan_in_batches,
    )

    exit_code = main(
        [
            "run-batch-execution",
            "--method",
            "lhs",
            "--sample-count",
            "2",
            "--batch-size",
            "2",
            "--seed",
            "11",
            "--altitude-min-ft",
            "12000",
            "--altitude-max-ft",
            "18000",
            "--speed-min-kt",
            "400",
            "--speed-max-kt",
            "480",
        ]
    )

    captured = capsys.readouterr()

    assert exit_code == 0
    assert captured.err == ""
    assert range_calls == [("range", 12_000.0, 18_000.0), ("range", 400.0, 480.0)]
    assert config_calls == [
        {
            "sampling_method": "lhs",
            "sample_count": 2,
            "seed": 11,
            "altitude_range": ("range", 12_000.0, 18_000.0),
            "speed_range": ("range", 400.0, 480.0),
        }
    ]
    assert generated_configs == [{"config": config_calls[0]}]
    assert batch_config_calls == [{"batch_size": 2}]
    assert len(executed_calls) == 1
    assert executed_calls[0][0] is generated_plan
    assert executed_calls[0][1] == {"batch_config": {"batch_size": 2}}
    assert_batch_execution_output(captured.out, "lhs")


def test_cli_run_batch_execution_converts_sampling_errors_to_parser_errors(
    capsys,
    monkeypatch,
):
    def fake_sampling_plan_config(**_kwargs):
        raise ValueError("sampling rejected")

    monkeypatch.setattr(cli, "SamplingPlanConfig", fake_sampling_plan_config)

    with pytest.raises(SystemExit) as exc_info:
        main(
            [
                "run-batch-execution",
                "--method",
                "lhs",
                "--sample-count",
                "3",
                "--batch-size",
                "2",
                "--seed",
                "2026",
            ]
        )

    captured = capsys.readouterr()

    assert exc_info.value.code == 2
    assert captured.out == ""
    assert "sampling rejected" in captured.err
    assert "usage: sandbox-aero" in captured.err


def test_cli_run_batch_execution_converts_batch_config_errors_to_parser_errors(
    capsys,
    monkeypatch,
):
    def fake_batch_execution_config(**_kwargs):
        raise ValueError("batch rejected")

    monkeypatch.setattr(cli, "BatchExecutionConfig", fake_batch_execution_config)

    with pytest.raises(SystemExit) as exc_info:
        main(
            [
                "run-batch-execution",
                "--method",
                "lhs",
                "--sample-count",
                "3",
                "--batch-size",
                "2",
                "--seed",
                "2026",
            ]
        )

    captured = capsys.readouterr()

    assert exc_info.value.code == 2
    assert captured.out == ""
    assert "batch rejected" in captured.err
    assert "usage: sandbox-aero" in captured.err


def test_cli_run_batch_execution_converts_execution_errors_to_parser_errors(
    capsys,
    monkeypatch,
):
    def fake_execute_sampling_plan_in_batches(*_args, **_kwargs):
        raise ValueError("execution rejected")

    monkeypatch.setattr(
        cli,
        "execute_sampling_plan_in_batches",
        fake_execute_sampling_plan_in_batches,
    )

    with pytest.raises(SystemExit) as exc_info:
        main(
            [
                "run-batch-execution",
                "--method",
                "mc",
                "--sample-count",
                "3",
                "--batch-size",
                "2",
                "--seed",
                "2026",
            ]
        )

    captured = capsys.readouterr()

    assert exc_info.value.code == 2
    assert captured.out == ""
    assert "execution rejected" in captured.err
    assert "usage: sandbox-aero" in captured.err


def test_cli_run_batch_execution_has_no_filesystem_side_effects(
    capsys,
    tmp_path,
    monkeypatch,
):
    monkeypatch.chdir(tmp_path)

    exit_code = main(
        [
            "run-batch-execution",
            "--method",
            "lhs",
            "--sample-count",
            "5",
            "--batch-size",
            "2",
            "--seed",
            "2026",
        ]
    )

    captured = capsys.readouterr()

    assert exit_code == 0
    assert captured.err == ""
    assert_batch_execution_output(captured.out, "lhs")
    assert list(tmp_path.iterdir()) == []
    assert not (tmp_path / "outputs").exists()


def test_cli_compare_reference_delegates_to_public_api_with_expected_config(
    capsys,
    monkeypatch,
):
    config_calls = []
    comparison_calls = []

    def fake_reference_comparison_config(**kwargs):
        config_calls.append(kwargs)
        return {"reference_config": kwargs}

    def fake_build_reference_comparison(config):
        comparison_calls.append(config)
        return make_reference_comparison_result()

    monkeypatch.setattr(cli, "ReferenceComparisonConfig", fake_reference_comparison_config)
    monkeypatch.setattr(cli, "build_reference_comparison", fake_build_reference_comparison)

    exit_code = main(
        [
            "compare-reference",
            "--sample-count",
            "120",
            "--batch-size",
            "20",
            "--seed",
            "7",
            "--reference-sample-count",
            "5000",
            "--reference-seed",
            "3026",
            "--reference-mode",
            "full",
            "--confidence-level",
            "0.9",
            "--relative-epsilon",
            "0.03",
            "--n-min",
            "40",
            "--k-confirm",
            "3",
            "--asapy-threshold",
            "0.04",
            "--fixed-budget",
            "80",
        ]
    )

    captured = capsys.readouterr()

    assert exit_code == 0
    assert captured.err == ""
    assert len(config_calls) == 1
    config_call = config_calls[0]
    assert config_call == {
        "sample_count": 120,
        "batch_size": 20,
        "campaign_seed": 7,
        "reference_sample_count": 5000,
        "reference_seed": 3026,
        "reference_mode": "full",
        "sampling_methods": ("lhs", "mc"),
        "confidence_level": 0.9,
        "relative_epsilon": 0.03,
        "n_min": 40,
        "k_confirm": 3,
        "asapy_threshold": 0.04,
        "fixed_budget": 80,
        "altitude_range": cli.SamplingRange(10_000.0, 35_000.0),
        "speed_range": cli.SamplingRange(350.0, 550.0),
    }
    assert comparison_calls == [{"reference_config": config_call}]
    assert "Reference summary" in captured.out
    assert "Reference comparison" in captured.out


def test_cli_compare_reference_accepts_explicit_smoke_values_and_sampling_methods(
    capsys,
    monkeypatch,
):
    config_calls = []

    def fake_reference_comparison_config(**kwargs):
        config_calls.append(kwargs)
        return {"reference_config": kwargs}

    def fake_build_reference_comparison(_config):
        return make_reference_comparison_result()

    monkeypatch.setattr(cli, "ReferenceComparisonConfig", fake_reference_comparison_config)
    monkeypatch.setattr(cli, "build_reference_comparison", fake_build_reference_comparison)

    exit_code = main(
        [
            "compare-reference",
            "--sample-count",
            "6",
            "--batch-size",
            "3",
            "--reference-sample-count",
            "12",
            "--reference-mode",
            "smoke",
            "--seed",
            "2026",
            "--reference-seed",
            "3026",
            "--sampling-method",
            "lhs",
            "--sampling-method",
            "mc",
            "--altitude-min-ft",
            "12000",
            "--altitude-max-ft",
            "18000",
            "--speed-min-kt",
            "400",
            "--speed-max-kt",
            "480",
        ]
    )

    captured = capsys.readouterr()

    assert exit_code == 0
    assert captured.err == ""
    assert config_calls[0]["sample_count"] == 6
    assert config_calls[0]["batch_size"] == 3
    assert config_calls[0]["campaign_seed"] == 2026
    assert config_calls[0]["reference_sample_count"] == 12
    assert config_calls[0]["reference_mode"] == "smoke"
    assert config_calls[0]["reference_seed"] == 3026
    assert config_calls[0]["sampling_methods"] == ("lhs", "mc")
    assert config_calls[0]["n_min"] == 6
    assert config_calls[0]["altitude_range"] == cli.SamplingRange(12_000.0, 18_000.0)
    assert config_calls[0]["speed_range"] == cli.SamplingRange(400.0, 480.0)


def test_cli_compare_reference_converts_config_errors_to_parser_errors(capsys, monkeypatch):
    def fake_reference_comparison_config(**_kwargs):
        raise ValueError("reference config rejected")

    monkeypatch.setattr(cli, "ReferenceComparisonConfig", fake_reference_comparison_config)

    with pytest.raises(SystemExit) as exc_info:
        main(
            [
                "compare-reference",
                "--sample-count",
                "6",
                "--batch-size",
                "3",
                "--reference-sample-count",
                "12",
                "--reference-mode",
                "smoke",
            ]
        )

    captured = capsys.readouterr()

    assert exc_info.value.code == 2
    assert captured.out == ""
    assert "reference config rejected" in captured.err
    assert "usage: sandbox-aero" in captured.err


def test_cli_compare_reference_converts_builder_errors_to_parser_errors(capsys, monkeypatch):
    def fake_build_reference_comparison(_config):
        raise ValueError("reference comparison rejected")

    monkeypatch.setattr(cli, "build_reference_comparison", fake_build_reference_comparison)

    with pytest.raises(SystemExit) as exc_info:
        main(
            [
                "compare-reference",
                "--sample-count",
                "6",
                "--batch-size",
                "3",
                "--reference-sample-count",
                "12",
                "--reference-mode",
                "smoke",
            ]
        )

    captured = capsys.readouterr()

    assert exc_info.value.code == 2
    assert captured.out == ""
    assert "reference comparison rejected" in captured.err
    assert "usage: sandbox-aero" in captured.err


def test_cli_compare_reference_prints_summary_before_comparison(capsys, monkeypatch):
    def fake_build_reference_comparison(_config):
        return make_reference_comparison_result()

    monkeypatch.setattr(cli, "build_reference_comparison", fake_build_reference_comparison)

    exit_code = main(
        [
            "compare-reference",
            "--sample-count",
            "6",
            "--batch-size",
            "3",
            "--reference-sample-count",
            "12",
            "--reference-mode",
            "smoke",
        ]
    )

    captured = capsys.readouterr()

    assert exit_code == 0
    assert captured.err == ""
    assert captured.out.index("Reference summary") < captured.out.index("Reference comparison")
    for header in REFERENCE_OUTPUT_REQUIRED_HEADERS:
        assert header in captured.out
    assert "empirical_high_sampling_approximation" in captured.out


def test_cli_compare_reference_output_preserves_conservative_wording(capsys, monkeypatch):
    def fake_build_reference_comparison(_config):
        return make_reference_comparison_result()

    monkeypatch.setattr(cli, "build_reference_comparison", fake_build_reference_comparison)

    exit_code = main(
        [
            "compare-reference",
            "--sample-count",
            "6",
            "--batch-size",
            "3",
            "--reference-sample-count",
            "12",
            "--reference-mode",
            "smoke",
        ]
    )

    captured = capsys.readouterr()
    lowercase_stdout = captured.out.lower()

    assert exit_code == 0
    assert captured.err == ""
    for forbidden_claim in REFERENCE_FORBIDDEN_CLAIMS:
        assert forbidden_claim not in lowercase_stdout


def test_cli_compare_reference_reduced_real_command_runs_successfully(capsys):
    exit_code = main(
        [
            "compare-reference",
            "--sample-count",
            "6",
            "--batch-size",
            "3",
            "--reference-sample-count",
            "12",
            "--reference-mode",
            "smoke",
            "--seed",
            "2026",
            "--reference-seed",
            "3026",
        ]
    )

    captured = capsys.readouterr()

    assert exit_code == 0
    assert captured.err == ""
    assert captured.out.index("Reference summary") < captured.out.index("Reference comparison")
    for sampling_method in ("lhs", "mc"):
        assert sampling_method in captured.out
    for header in REFERENCE_OUTPUT_REQUIRED_HEADERS:
        assert header in captured.out


def test_cli_compare_reference_has_no_filesystem_side_effects(capsys, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    exit_code = main(
        [
            "compare-reference",
            "--sample-count",
            "6",
            "--batch-size",
            "3",
            "--reference-sample-count",
            "12",
            "--reference-mode",
            "smoke",
        ]
    )

    captured = capsys.readouterr()

    assert exit_code == 0
    assert captured.err == ""
    assert list(tmp_path.iterdir()) == []
    assert not (tmp_path / "outputs").exists()


def test_cli_compare_reference_writes_only_explicit_csv_outputs(
    capsys,
    tmp_path,
    monkeypatch,
):
    monkeypatch.chdir(tmp_path)
    summary_path = tmp_path / "reference_summary.csv"
    comparison_path = tmp_path / "reference_comparison.csv"

    exit_code = main(
        [
            "compare-reference",
            "--sample-count",
            "6",
            "--batch-size",
            "3",
            "--reference-sample-count",
            "12",
            "--reference-mode",
            "smoke",
            "--reference-summary-csv",
            str(summary_path),
            "--reference-comparison-csv",
            str(comparison_path),
        ]
    )

    captured = capsys.readouterr()
    summary_frame = pd.read_csv(summary_path)
    comparison_frame = pd.read_csv(comparison_path)

    assert exit_code == 0
    assert captured.err == ""
    assert sorted(path.name for path in tmp_path.iterdir()) == [
        "reference_comparison.csv",
        "reference_summary.csv",
    ]
    assert list(summary_frame.columns) == list(REFERENCE_SUMMARY_COLUMNS)
    assert list(comparison_frame.columns) == list(REFERENCE_COMPARISON_COLUMNS)
    assert not (tmp_path / "outputs").exists()


def test_cli_build_article_package_delegates_to_public_api_with_expected_config(
    capsys,
    monkeypatch,
    tmp_path,
):
    config_calls = []
    package_calls = []

    def fake_article_package_config(**kwargs):
        config_calls.append(kwargs)
        return {"article_config": kwargs}

    def fake_build_article_package(config):
        package_calls.append(config)
        return make_article_package_result(tmp_path / "article_ready", run_id="article_run")

    monkeypatch.setattr(cli, "ArticlePackageConfig", fake_article_package_config)
    monkeypatch.setattr(cli, "build_article_package", fake_build_article_package)

    exit_code = main(
        [
            "build-article-package",
            "--run-id",
            "article_run",
            "--package-mode",
            "smoke",
            "--output-root",
            str(tmp_path / "article_ready"),
            "--sample-count",
            "120",
            "--batch-size",
            "20",
            "--seed",
            "7",
            "--reference-sample-count",
            "5000",
            "--reference-seed",
            "3026",
            "--confidence-level",
            "0.9",
            "--relative-epsilon",
            "0.03",
            "--n-min",
            "40",
            "--k-confirm",
            "3",
            "--asapy-threshold",
            "0.04",
            "--fixed-budget",
            "80",
        ]
    )

    captured = capsys.readouterr()

    assert exit_code == 0
    assert captured.err == ""
    assert len(config_calls) == 1
    config_call = config_calls[0]
    assert config_call == {
        "run_id": "article_run",
        "package_mode": "smoke",
        "output_root": tmp_path / "article_ready",
        "sample_count": 120,
        "batch_size": 20,
        "campaign_seed": 7,
        "reference_sample_count": 5000,
        "reference_seed": 3026,
        "sampling_methods": ("lhs", "mc"),
        "confidence_level": 0.9,
        "relative_epsilon": 0.03,
        "n_min": 40,
        "k_confirm": 3,
        "asapy_threshold": 0.04,
        "fixed_budget": 80,
        "altitude_range": cli.SamplingRange(10_000.0, 35_000.0),
        "speed_range": cli.SamplingRange(350.0, 550.0),
    }
    assert package_calls == [{"article_config": config_call}]
    assert "Article package built" in captured.out
    assert "Package directory:" in captured.out
    assert "Manifest:" in captured.out
    assert "Crosswalk:" in captured.out


def test_cli_build_article_package_accepts_explicit_smoke_values_and_sampling_methods(
    capsys,
    monkeypatch,
    tmp_path,
):
    config_calls = []

    def fake_article_package_config(**kwargs):
        config_calls.append(kwargs)
        return {"article_config": kwargs}

    def fake_build_article_package(_config):
        return make_article_package_result(tmp_path / "article_ready", run_id="cli_smoke")

    monkeypatch.setattr(cli, "ArticlePackageConfig", fake_article_package_config)
    monkeypatch.setattr(cli, "build_article_package", fake_build_article_package)

    exit_code = main(
        [
            "build-article-package",
            "--run-id",
            "cli_smoke",
            "--package-mode",
            "smoke",
            "--reference-mode",
            "smoke",
            "--output-root",
            str(tmp_path / "article_ready"),
            "--sample-count",
            "6",
            "--batch-size",
            "3",
            "--reference-sample-count",
            "12",
            "--seed",
            "2026",
            "--reference-seed",
            "3026",
            "--sampling-method",
            "lhs",
            "--sampling-method",
            "mc",
            "--altitude-min-ft",
            "12000",
            "--altitude-max-ft",
            "18000",
            "--speed-min-kt",
            "400",
            "--speed-max-kt",
            "480",
        ]
    )

    captured = capsys.readouterr()

    assert exit_code == 0
    assert captured.err == ""
    assert config_calls[0]["run_id"] == "cli_smoke"
    assert config_calls[0]["package_mode"] == "smoke"
    assert config_calls[0]["output_root"] == tmp_path / "article_ready"
    assert config_calls[0]["sample_count"] == 6
    assert config_calls[0]["batch_size"] == 3
    assert config_calls[0]["campaign_seed"] == 2026
    assert config_calls[0]["reference_sample_count"] == 12
    assert config_calls[0]["reference_seed"] == 3026
    assert config_calls[0]["sampling_methods"] == ("lhs", "mc")
    assert config_calls[0]["n_min"] == 6
    assert config_calls[0]["altitude_range"] == cli.SamplingRange(12_000.0, 18_000.0)
    assert config_calls[0]["speed_range"] == cli.SamplingRange(400.0, 480.0)
    assert "WARNING: smoke package" in captured.out


def test_cli_build_article_package_uses_default_sampling_methods_when_omitted(
    capsys,
    monkeypatch,
    tmp_path,
):
    config_calls = []

    def fake_article_package_config(**kwargs):
        config_calls.append(kwargs)
        return {"article_config": kwargs}

    def fake_build_article_package(_config):
        return make_article_package_result(tmp_path / "article_ready", run_id="cli_defaults")

    monkeypatch.setattr(cli, "ArticlePackageConfig", fake_article_package_config)
    monkeypatch.setattr(cli, "build_article_package", fake_build_article_package)

    exit_code = main(
        [
            "build-article-package",
            "--run-id",
            "cli_defaults",
            "--package-mode",
            "smoke",
            "--output-root",
            str(tmp_path / "article_ready"),
            "--sample-count",
            "6",
            "--batch-size",
            "3",
            "--reference-sample-count",
            "12",
        ]
    )

    captured = capsys.readouterr()

    assert exit_code == 0
    assert captured.err == ""
    assert config_calls[0]["sampling_methods"] == ("lhs", "mc")


def test_cli_build_article_package_converts_config_errors_to_parser_errors(
    capsys,
    monkeypatch,
    tmp_path,
):
    def fake_article_package_config(**_kwargs):
        raise ValueError("article config rejected")

    monkeypatch.setattr(cli, "ArticlePackageConfig", fake_article_package_config)

    with pytest.raises(SystemExit) as exc_info:
        main(
            [
                "build-article-package",
                "--run-id",
                "cli_smoke",
                "--package-mode",
                "smoke",
                "--output-root",
                str(tmp_path / "article_ready"),
                "--sample-count",
                "6",
                "--batch-size",
                "3",
                "--reference-sample-count",
                "12",
            ]
        )

    captured = capsys.readouterr()

    assert exc_info.value.code == 2
    assert captured.out == ""
    assert "article config rejected" in captured.err
    assert "usage: sandbox-aero" in captured.err


def test_cli_build_article_package_converts_builder_errors_to_parser_errors(
    capsys,
    monkeypatch,
    tmp_path,
):
    def fake_build_article_package(_config):
        raise ValueError("article package rejected")

    monkeypatch.setattr(cli, "build_article_package", fake_build_article_package)

    with pytest.raises(SystemExit) as exc_info:
        main(
            [
                "build-article-package",
                "--run-id",
                "cli_smoke",
                "--package-mode",
                "smoke",
                "--output-root",
                str(tmp_path / "article_ready"),
                "--sample-count",
                "6",
                "--batch-size",
                "3",
                "--reference-sample-count",
                "12",
            ]
        )

    captured = capsys.readouterr()

    assert exc_info.value.code == 2
    assert captured.out == ""
    assert "article package rejected" in captured.err
    assert "usage: sandbox-aero" in captured.err


def test_cli_build_article_package_prints_stable_artifact_paths_and_smoke_warning(
    capsys,
    monkeypatch,
    tmp_path,
):
    def fake_build_article_package(_config):
        return make_article_package_result(tmp_path / "article_ready", run_id="cli_smoke")

    monkeypatch.setattr(cli, "build_article_package", fake_build_article_package)

    exit_code = main(
        [
            "build-article-package",
            "--run-id",
            "cli_smoke",
            "--package-mode",
            "smoke",
            "--output-root",
            str(tmp_path / "article_ready"),
            "--sample-count",
            "6",
            "--batch-size",
            "3",
            "--reference-sample-count",
            "12",
        ]
    )

    captured = capsys.readouterr()
    result = make_article_package_result(tmp_path / "article_ready", run_id="cli_smoke")

    assert exit_code == 0
    assert captured.err == ""
    assert f"Package directory: {result.package_dir}" in captured.out
    assert f"Manifest: {result.manifest_path}" in captured.out
    assert f"Crosswalk: {result.crosswalk_path}" in captured.out
    assert "Data artifacts:" in captured.out
    assert "Table artifacts:" in captured.out
    assert "Figure artifacts:" in captured.out
    for path in (*result.data_paths, *result.table_paths, *result.figure_paths):
        assert f"  - {path}" in captured.out
    assert "WARNING: smoke package" in captured.out


def test_cli_build_article_package_output_preserves_safe_methodological_language(
    capsys,
    monkeypatch,
    tmp_path,
):
    def fake_build_article_package(_config):
        return make_article_package_result(tmp_path / "article_ready", run_id="cli_smoke")

    monkeypatch.setattr(cli, "build_article_package", fake_build_article_package)

    exit_code = main(
        [
            "build-article-package",
            "--run-id",
            "cli_smoke",
            "--package-mode",
            "smoke",
            "--output-root",
            str(tmp_path / "article_ready"),
            "--sample-count",
            "6",
            "--batch-size",
            "3",
            "--reference-sample-count",
            "12",
        ]
    )

    captured = capsys.readouterr()
    lowercase_stdout = captured.out.lower()

    assert exit_code == 0
    assert captured.err == ""
    for forbidden_claim in ARTICLE_PACKAGE_FORBIDDEN_CLAIMS:
        assert forbidden_claim not in lowercase_stdout


def test_cli_build_article_package_reduced_real_command_writes_complete_smoke_package(
    capsys,
    tmp_path,
    monkeypatch,
):
    monkeypatch.chdir(tmp_path)
    output_root = tmp_path / "article_ready"

    exit_code = main(
        [
            "build-article-package",
            "--run-id",
            "cli_smoke",
            "--package-mode",
            "smoke",
            "--output-root",
            str(output_root),
            "--sample-count",
            "6",
            "--batch-size",
            "3",
            "--reference-sample-count",
            "12",
            "--seed",
            "2026",
            "--reference-seed",
            "3026",
        ]
    )

    captured = capsys.readouterr()
    package_dir = output_root / "cli_smoke"
    produced_files = [path for path in package_dir.rglob("*") if path.is_file()]

    assert exit_code == 0
    assert captured.err == ""
    assert f"Package directory: {package_dir}" in captured.out
    assert sorted(path.relative_to(package_dir) for path in produced_files) == sorted(
        REQUIRED_ARTIFACT_RELATIVE_PATHS
    )
    assert (package_dir / "manifest.json").is_file()
    assert (package_dir / "crosswalk.csv").is_file()
    assert (package_dir / "data" / "reference_summary.csv").is_file()
    assert (package_dir / "data" / "reference_comparison.csv").is_file()
    assert (package_dir / "tables" / "table_1_experimental_configuration.csv").is_file()
    assert (package_dir / "tables" / "table_2_method_comparison.csv").is_file()
    for figure_path in (package_dir / "figures").glob("*.pdf"):
        assert figure_path.stat().st_size > 100

    manifest = json.loads((package_dir / "manifest.json").read_text(encoding="utf-8"))
    crosswalk = pd.read_csv(package_dir / "crosswalk.csv")
    assert manifest["package_mode"] == "smoke"
    assert manifest["reference_mode"] == "smoke"
    assert set(crosswalk["package_mode"]) == {"smoke"}


def test_cli_build_article_package_creates_no_files_outside_configured_package_dir(
    capsys,
    tmp_path,
    monkeypatch,
):
    monkeypatch.chdir(tmp_path)
    output_root = tmp_path / "article_ready"

    exit_code = main(
        [
            "build-article-package",
            "--run-id",
            "cli_bounds",
            "--package-mode",
            "smoke",
            "--output-root",
            str(output_root),
            "--sample-count",
            "6",
            "--batch-size",
            "3",
            "--reference-sample-count",
            "12",
        ]
    )

    captured = capsys.readouterr()
    package_dir = output_root / "cli_bounds"
    all_files = [path for path in tmp_path.rglob("*") if path.is_file()]

    assert exit_code == 0
    assert captured.err == ""
    assert all_files
    for path in all_files:
        path.resolve().relative_to(package_dir.resolve())
    assert sorted(path.name for path in tmp_path.iterdir()) == ["article_ready"]
    assert not (tmp_path / "outputs").exists()


@pytest.mark.parametrize(
    ("arguments", "expected_message"),
    [
        (["--package-mode", "development"], "invalid choice: 'development'"),
        (["--package-mode", "smoke", "--reference-mode", "full"], "reference_mode"),
        (["--package-mode", "smoke", "--run-id", "../unsafe"], "run_id"),
    ],
)
def test_cli_build_article_package_invalid_arguments_fail_before_writing_files(
    arguments,
    expected_message,
    capsys,
    tmp_path,
    monkeypatch,
):
    monkeypatch.chdir(tmp_path)
    output_root = tmp_path / "article_ready"

    with pytest.raises(SystemExit) as exc_info:
        main(
            [
                "build-article-package",
                "--run-id",
                "cli_invalid",
                "--output-root",
                str(output_root),
                "--sample-count",
                "6",
                "--batch-size",
                "3",
                "--reference-sample-count",
                "12",
                *arguments,
            ]
        )

    captured = capsys.readouterr()

    assert exc_info.value.code == 2
    assert captured.out == ""
    assert expected_message in captured.err
    assert "usage: sandbox-aero" in captured.err
    assert list(tmp_path.iterdir()) == []
    assert not output_root.exists()


def test_cli_compare_stopping_accepts_valid_arguments_and_delegates_to_public_api(
    capsys,
    monkeypatch,
):
    comparison_calls = []

    def fake_build_stopping_comparison(**kwargs):
        comparison_calls.append(kwargs)
        return StoppingComparisonResult(
            batch_history=pd.DataFrame(),
            final_comparison=make_final_comparison_table(),
        )

    monkeypatch.setattr(cli, "build_stopping_comparison", fake_build_stopping_comparison)

    exit_code = main(
        [
            "compare-stopping",
            "--sample-count",
            "1000",
            "--batch-size",
            "50",
            "--seed",
            "2026",
        ]
    )

    captured = capsys.readouterr()

    assert exit_code == 0
    assert captured.err == ""
    assert comparison_calls == [
        {
            "sample_count": 1000,
            "batch_size": 50,
            "seed": 2026,
            "confidence_level": 0.95,
            "relative_epsilon": 0.02,
            "n_min": 100,
            "k_confirm": 2,
            "asapy_threshold": 0.02,
            "fixed_budget": None,
        }
    ]
    for header in COMPARISON_REQUIRED_HEADERS:
        assert header in captured.out


def test_cli_compare_stopping_accepts_explicit_stopping_thresholds(capsys, monkeypatch):
    comparison_calls = []

    def fake_build_stopping_comparison(**kwargs):
        comparison_calls.append(kwargs)
        return StoppingComparisonResult(
            batch_history=pd.DataFrame(),
            final_comparison=make_final_comparison_table(),
        )

    monkeypatch.setattr(cli, "build_stopping_comparison", fake_build_stopping_comparison)

    exit_code = main(
        [
            "compare-stopping",
            "--sample-count",
            "120",
            "--batch-size",
            "20",
            "--seed",
            "7",
            "--confidence-level",
            "0.9",
            "--relative-epsilon",
            "0.03",
            "--n-min",
            "40",
            "--k-confirm",
            "3",
            "--asapy-threshold",
            "0.04",
            "--fixed-budget",
            "80",
        ]
    )

    captured = capsys.readouterr()

    assert exit_code == 0
    assert captured.err == ""
    assert comparison_calls == [
        {
            "sample_count": 120,
            "batch_size": 20,
            "seed": 7,
            "confidence_level": 0.9,
            "relative_epsilon": 0.03,
            "n_min": 40,
            "k_confirm": 3,
            "asapy_threshold": 0.04,
            "fixed_budget": 80,
        }
    ]


@pytest.mark.parametrize(
    ("arguments", "expected_message"),
    [
        (["--sample-count", "0", "--batch-size", "3", "--seed", "2026"], "sample_count"),
        (
            [
                "--sample-count",
                "6",
                "--batch-size",
                "0",
                "--seed",
                "2026",
                "--n-min",
                "3",
            ],
            "batch_size",
        ),
        (
            ["--sample-count", "6", "--batch-size", "3", "--seed", "2026", "--n-min", "7"],
            "n_min must be less than or equal to n_max",
        ),
    ],
)
def test_cli_compare_stopping_converts_domain_errors_to_parser_errors(
    arguments,
    expected_message,
    capsys,
):
    with pytest.raises(SystemExit) as exc_info:
        main(["compare-stopping", *arguments])

    captured = capsys.readouterr()

    assert exc_info.value.code == 2
    assert captured.out == ""
    assert expected_message in captured.err
    assert "usage: sandbox-aero" in captured.err


def test_cli_compare_stopping_converts_comparison_errors_to_parser_errors(capsys, monkeypatch):
    def fake_build_stopping_comparison(**_kwargs):
        raise ValueError("comparison rejected")

    monkeypatch.setattr(cli, "build_stopping_comparison", fake_build_stopping_comparison)

    with pytest.raises(SystemExit) as exc_info:
        main(
            [
                "compare-stopping",
                "--sample-count",
                "6",
                "--batch-size",
                "3",
                "--seed",
                "2026",
            ]
        )

    captured = capsys.readouterr()

    assert exc_info.value.code == 2
    assert captured.out == ""
    assert "comparison rejected" in captured.err
    assert "usage: sandbox-aero" in captured.err


def test_cli_compare_stopping_prints_default_matrix_for_small_deterministic_campaign(capsys):
    exit_code = main(
        [
            "compare-stopping",
            "--sample-count",
            "6",
            "--batch-size",
            "3",
            "--seed",
            "2026",
            "--n-min",
            "3",
        ]
    )

    captured = capsys.readouterr()

    assert exit_code == 0
    assert captured.err == ""
    for header in COMPARISON_REQUIRED_HEADERS:
        assert header in captured.out
    for sampling_method in ("lhs", "mc"):
        assert sampling_method in captured.out
    for stopping_method in (
        "fixed_budget",
        "naive_fwci",
        "confirmed_fwci",
        "asapy_relative_change",
    ):
        assert stopping_method in captured.out
    for evaluation_mode in ("replay", "operational_stop"):
        assert evaluation_mode in captured.out


def test_cli_compare_stopping_has_no_filesystem_side_effects(capsys, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    exit_code = main(
        [
            "compare-stopping",
            "--sample-count",
            "6",
            "--batch-size",
            "3",
            "--seed",
            "2026",
            "--n-min",
            "3",
        ]
    )

    captured = capsys.readouterr()

    assert exit_code == 0
    assert captured.err == ""
    assert list(tmp_path.iterdir()) == []
    assert not (tmp_path / "outputs").exists()


def test_cli_compare_stopping_writes_only_final_comparison_csv(
    capsys,
    tmp_path,
    monkeypatch,
):
    monkeypatch.chdir(tmp_path)
    csv_path = tmp_path / "stopping.csv"

    exit_code = main(
        [
            "compare-stopping",
            "--sample-count",
            "6",
            "--batch-size",
            "3",
            "--seed",
            "2026",
            "--n-min",
            "3",
            "--output-csv",
            str(csv_path),
        ]
    )

    captured = capsys.readouterr()
    csv_frame = pd.read_csv(csv_path)

    assert exit_code == 0
    assert captured.err == ""
    assert sorted(path.name for path in tmp_path.iterdir()) == ["stopping.csv"]
    assert list(csv_frame.columns) == list(FINAL_COMPARISON_COLUMNS)
    assert STOPPING_REFERENCE_COMPARISON_COLUMNS.isdisjoint(csv_frame.columns)
    assert "batch_id" not in csv_frame.columns
    assert len(csv_frame) == 2 * 4 * 2


def test_cli_compare_stopping_output_preserves_safe_methodological_language(capsys):
    exit_code = main(
        [
            "compare-stopping",
            "--sample-count",
            "6",
            "--batch-size",
            "3",
            "--seed",
            "2026",
            "--n-min",
            "3",
        ]
    )

    captured = capsys.readouterr()
    lowercase_stdout = captured.out.lower()

    assert exit_code == 0
    assert captured.err == ""
    for forbidden_claim in COMPARISON_FORBIDDEN_CLAIMS:
        assert forbidden_claim not in lowercase_stdout
    for reference_column in STOPPING_REFERENCE_COMPARISON_COLUMNS:
        assert reference_column not in captured.out


def test_cli_preview_sampling_plan_rejects_zero_sample_count(capsys):
    with pytest.raises(SystemExit) as exc_info:
        main(
            [
                "preview-sampling-plan",
                "--method",
                "lhs",
                "--sample-count",
                "0",
                "--seed",
                "2026",
            ]
        )

    captured = capsys.readouterr()

    assert exc_info.value.code == 2
    assert captured.out == ""
    assert "sample_count must be positive" in captured.err
    assert "usage: sandbox-aero" in captured.err


@pytest.mark.parametrize(
    "range_arguments",
    [
        ["--altitude-min-ft", "35000", "--altitude-max-ft", "10000"],
        ["--speed-min-kt", "550", "--speed-max-kt", "350"],
    ],
)
def test_cli_preview_sampling_plan_rejects_invalid_ranges(range_arguments, capsys):
    with pytest.raises(SystemExit) as exc_info:
        main(
            [
                "preview-sampling-plan",
                "--method",
                "mc",
                "--sample-count",
                "5",
                "--seed",
                "2026",
                *range_arguments,
            ]
        )

    captured = capsys.readouterr()

    assert exc_info.value.code == 2
    assert captured.out == ""
    assert "upper must be greater than lower" in captured.err
    assert "usage: sandbox-aero" in captured.err


def test_cli_preview_sampling_plan_rejects_invalid_method(capsys):
    with pytest.raises(SystemExit) as exc_info:
        main(
            [
                "preview-sampling-plan",
                "--method",
                "grid",
                "--sample-count",
                "5",
                "--seed",
                "2026",
            ]
        )

    captured = capsys.readouterr()

    assert exc_info.value.code == 2
    assert captured.out == ""
    assert "invalid choice: 'grid'" in captured.err
    assert "usage: sandbox-aero" in captured.err


def test_cli_runs_smoke_scenario(capsys, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    exit_code = main(["smoke-scenario"])

    captured = capsys.readouterr()

    assert exit_code == 0
    assert captured.err == ""
    assert list(tmp_path.iterdir()) == []
    assert "Sandbox Aero reduced route-model smoke: SUCCESS" in captured.out
    assert "label: synthetic-route-model-v1" in captured.out
    assert "kind: reduced synthetic route model bench" in captured.out
    assert "route_distance_nm" in captured.out
    assert "altitude_ft" in captured.out
    assert "speed_kt" in captured.out
    assert "seed" in captured.out
    assert "fuel_consumed" in captured.out
    assert "time_of_flight_hours" in captured.out
    assert "synthetic_units" in captured.out
    assert "Diagnostics:" in captured.out
    assert "wind_component_kt" in captured.out
    assert "noise_factor" in captured.out
    assert "ground_speed_kt" in captured.out
    assert "lift_drag_ratio" in captured.out
    assert "reduced synthetic route-model metric" in captured.out
    assert "not ASA" in captured.out
    assert "not real AsaPy" in captured.out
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


def test_cli_smoke_scenario_outputs_parseable_diagnostics(capsys):
    exit_code = main(["smoke-scenario"])

    captured = capsys.readouterr()
    output_values = _parse_cli_key_values(captured.out)

    assert exit_code == 0
    assert isfinite(output_values["wind_component_kt"])
    assert output_values["noise_factor"] > 0.0
    assert output_values["ground_speed_kt"] > 0.0
    assert output_values["lift_drag_ratio"] > 0.0


def test_cli_smoke_scenario_preserves_safe_language(capsys):
    exit_code = main(["smoke-scenario"])

    captured = capsys.readouterr()
    lowercase_stdout = captured.out.lower()

    assert exit_code == 0
    assert "not asa" in lowercase_stdout
    assert "not real asapy" in lowercase_stdout
    assert "not a high-fidelity aeronautical simulator" in lowercase_stdout
    assert "validated aircraft simulator" not in lowercase_stdout
    assert "realistic physical aircraft model" not in lowercase_stdout
    assert "bada implementation" not in lowercase_stdout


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


def test_cli_smoke_scenario_converts_domain_errors_to_parser_errors(capsys, monkeypatch):
    def fake_run_route_scenario(_scenario_input):
        raise ValueError("scenario rejected")

    monkeypatch.setattr(cli, "run_route_scenario", fake_run_route_scenario)

    with pytest.raises(SystemExit) as exc_info:
        main(["smoke-scenario"])

    captured = capsys.readouterr()

    assert exc_info.value.code == 2
    assert captured.out == ""
    assert "scenario rejected" in captured.err
    assert "usage: sandbox-aero" in captured.err
