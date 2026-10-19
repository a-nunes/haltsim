import subprocess
import sys

import pytest

from sandbox_aero.reporting.campaign_results import load_campaign_result_files
from sandbox_aero.sampling.campaign_plans import CampaignPlansConfig, write_campaign_plans
from sandbox_aero.sampling.plans import SamplingPlanConfig


def test_real_online_cli_export_and_refusal_to_overwrite(tmp_path):
    path = write_campaign_plans(
        CampaignPlansConfig(1, SamplingPlanConfig("mc", 10, 2026)), tmp_path / "plans"
    )[0]
    output = tmp_path / "online"
    command = [
        "sandbox-aero",
        "run-online-campaign",
        "--input-csv",
        str(path),
        "--output-dir",
        str(output),
        "--procedure",
        "fixed_budget",
        "--fixed-budget",
        "5",
        "--n-max",
        "10",
        "--code-revision",
        "test-dirty",
    ]
    result = subprocess.run(command, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    restored = load_campaign_result_files(output)
    assert restored["manifest"]["cost"] == 5
    assert len(restored["observations"]) == 5
    assert restored["manifest"]["status"] == "completed"
    before = (output / "manifest.json").read_bytes()
    result = subprocess.run(command, capture_output=True, text=True)
    assert result.returncode == 2
    assert (output / "manifest.json").read_bytes() == before


@pytest.mark.parametrize("width,status", [(10000.0, "completed"), (0.001, "n_max_reached")])
def test_chow_robbins_real_cli_preserves_native_output_and_parameters(tmp_path, width, status):
    path = write_campaign_plans(
        CampaignPlansConfig(1, SamplingPlanConfig("mc", 7, 2026)), tmp_path / "plans"
    )[0]
    output = tmp_path / "chow"
    result = subprocess.run(
        [
            "sandbox-aero",
            "run-online-campaign",
            "--input-csv",
            str(path),
            "--output-dir",
            str(output),
            "--procedure",
            "chow_robbins",
            "--pilot-size",
            "5",
            "--absolute-half-width",
            str(width),
            "--n-max",
            "7",
            "--confidence-level",
            "0.95",
            "--code-revision",
            "test-dirty",
        ],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    restored = load_campaign_result_files(output)
    assert restored["manifest"]["status"] == status
    assert restored["manifest"]["provenance"]["procedure_config"] == {
        "pilot_size": 5,
        "absolute_half_width": width,
        "confidence_level": 0.95,
    }
    if status == "completed":
        assert restored["manifest"]["cost"] == 5
        lower, upper = restored["outcome"]["interval"]
        assert upper - lower == pytest.approx(2 * width)
    else:
        assert restored["manifest"]["cost"] == 7
        assert restored["outcome"]["interval"] is None
        assert [event["fulfilled"] for event in restored["events"]] == [5, 1, 1]


@pytest.mark.parametrize(
    "width,status,cost", [(10000.0, "completed", 8), (0.001, "budget_insufficient", 3)]
)
def test_steland_chang_real_cli_counts_preliminaries_and_preserves_stages(
    tmp_path, width, status, cost
):
    path = write_campaign_plans(
        CampaignPlansConfig(1, SamplingPlanConfig("mc", 20, 2026)), tmp_path / "plans"
    )[0]
    output = tmp_path / "steland"
    result = subprocess.run(
        [
            "sandbox-aero",
            "run-online-campaign",
            "--input-csv",
            str(path),
            "--output-dir",
            str(output),
            "--procedure",
            "steland_chang",
            "--minimum-initial-size",
            "5",
            "--absolute-half-width",
            str(width),
            "--n-max",
            "20",
            "--code-revision",
            "test-dirty",
        ],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    data = load_campaign_result_files(output)
    assert data["manifest"]["status"] == status
    assert data["manifest"]["cost"] == cost
    assert data["manifest"]["provenance"]["procedure_config"]["minimum_initial_size"] == 5
    if status == "completed":
        responses = [float(row["response"]) for row in data["observations"]][3:]
        assert data["outcome"]["estimate"] == pytest.approx(sum(responses) / len(responses))
        assert [e["fulfilled"] for e in data["events"]] == [3, 5]
    else:
        assert data["outcome"]["estimate"] is None
        assert data["outcome"]["interval"] is None
        assert data["events"][-1]["fulfilled"] == 0


def test_hu_multistage_real_cli_exports_resolved_correction(tmp_path):
    from statistics import NormalDist

    path = write_campaign_plans(
        CampaignPlansConfig(1, SamplingPlanConfig("mc", 60, 2026)), tmp_path / "plans"
    )[0]
    output = tmp_path / "hu"
    result = subprocess.run(
        [
            "sandbox-aero",
            "run-online-campaign",
            "--input-csv",
            str(path),
            "--output-dir",
            str(output),
            "--procedure",
            "hu_multistage",
            "--pilot-size",
            "51",
            "--group-size",
            "5",
            "--rho",
            "0.5",
            "--absolute-half-width",
            "10000",
            "--n-max",
            "60",
            "--code-revision",
            "test-dirty",
        ],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    data = load_campaign_result_files(output)
    assert data["manifest"]["status"] == "completed"
    assert data["manifest"]["cost"] == 51
    assert [e["fulfilled"] for e in data["events"]] == [51]
    settings = data["manifest"]["provenance"]["procedure_config"]
    assert settings["epsilon"] == pytest.approx(NormalDist().inv_cdf(0.975) ** 2 + 5)
    assert settings["group_size"] == 5 and settings["rho"] == 0.5
    assert data["outcome"]["stop_reason"] == "multistage_completed"


@pytest.mark.parametrize("width,status", [(10000.0, "completed"), (0.001, "n_max_reached")])
def test_hu_double_sequential_real_cli_exports_native_state(tmp_path, width, status):
    path = write_campaign_plans(
        CampaignPlansConfig(1, SamplingPlanConfig("mc", 61, 2026)), tmp_path / "plans"
    )[0]
    output = tmp_path / "hu_double"
    result = subprocess.run(
        [
            "sandbox-aero",
            "run-online-campaign",
            "--input-csv",
            str(path),
            "--output-dir",
            str(output),
            "--procedure",
            "hu_double_sequential",
            "--pilot-size",
            "51",
            "--group-size",
            "5",
            "--rho",
            "0.5",
            "--absolute-half-width",
            str(width),
            "--n-max",
            "61",
            "--code-revision",
            "test-dirty",
        ],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    data = load_campaign_result_files(output)
    assert data["manifest"]["status"] == status
    settings = data["manifest"]["provenance"]["procedure_config"]
    assert settings["group_size"] == 5 and "epsilon" not in settings
    if status == "completed":
        assert data["manifest"]["cost"] == 51
        assert data["outcome"]["stop_reason"] == "double_sequential_completed"
    else:
        assert data["manifest"]["cost"] == 61
        assert data["outcome"]["interval"] is None
        assert [e["fulfilled"] for e in data["events"]] == [51, 5, 5]


@pytest.mark.parametrize("width,status", [(10000.0, "completed"), (0.001, "n_max_reached")])
def test_grouped_contrast_real_cli_counts_groups_and_exports_config(tmp_path, width, status):
    path = write_campaign_plans(
        CampaignPlansConfig(1, SamplingPlanConfig("mc", 60, 2026)), tmp_path / "plans"
    )[0]
    output = tmp_path / "contrast"
    result = subprocess.run(
        [
            "sandbox-aero",
            "run-online-campaign",
            "--input-csv",
            str(path),
            "--output-dir",
            str(output),
            "--procedure",
            "grouped_contrast",
            "--pilot-groups",
            "10",
            "--group-size",
            "5",
            "--absolute-half-width",
            str(width),
            "--n-max",
            "60",
            "--code-revision",
            "test-dirty",
        ],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    data = load_campaign_result_files(output)
    assert data["manifest"]["status"] == status
    settings = data["manifest"]["provenance"]["procedure_config"]
    assert settings["pilot_groups"] == 10 and settings["group_size"] == 5
    if status == "completed":
        assert data["manifest"]["cost"] == 50
        assert data["outcome"]["stop_reason"] == "grouped_contrast_completed"
    else:
        assert data["manifest"]["cost"] == 60
        assert data["outcome"]["interval"] is None
        assert [e["fulfilled"] for e in data["events"]] == [50, 5, 5]


@pytest.mark.parametrize("width,status", [(10000.0, "completed"), (0.001, "n_max_reached")])
def test_grouped_variance_real_cli_preserves_config_and_native_interval(tmp_path, width, status):
    path = write_campaign_plans(
        CampaignPlansConfig(1, SamplingPlanConfig("mc", 60, 2026)), tmp_path / "plans"
    )[0]
    output = tmp_path / "variance"
    result = subprocess.run(
        [
            "sandbox-aero",
            "run-online-campaign",
            "--input-csv",
            str(path),
            "--output-dir",
            str(output),
            "--procedure",
            "grouped_variance",
            "--pilot-groups",
            "10",
            "--group-size",
            "5",
            "--absolute-half-width",
            str(width),
            "--n-max",
            "60",
            "--code-revision",
            "test-dirty",
        ],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    data = load_campaign_result_files(output)
    assert data["manifest"]["status"] == status
    assert data["manifest"]["provenance"]["procedure_config"]["pilot_groups"] == 10
    if status == "completed":
        assert data["manifest"]["cost"] == 50
        assert data["outcome"]["stop_reason"] == "grouped_variance_completed"
    else:
        assert data["manifest"]["cost"] == 60 and data["outcome"]["interval"] is None
        assert [e["fulfilled"] for e in data["events"]] == [50, 5, 5]


@pytest.mark.parametrize("epsilon,status", [(1.0, "completed"), (0.000001, "n_max_reached")])
def test_relative_magnitude_real_cli_exports_full_width_parameter(tmp_path, epsilon, status):
    path = write_campaign_plans(
        CampaignPlansConfig(1, SamplingPlanConfig("mc", 60, 2026)), tmp_path / "plans"
    )[0]
    output = tmp_path / "relative"
    result = subprocess.run(
        [
            "sandbox-aero",
            "run-online-campaign",
            "--input-csv",
            str(path),
            "--output-dir",
            str(output),
            "--procedure",
            "relative_magnitude",
            "--n-min",
            "50",
            "--batch-size",
            "5",
            "--relative-width",
            str(epsilon),
            "--n-max",
            "60",
            "--code-revision",
            "test-dirty",
        ],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    data = load_campaign_result_files(output)
    assert data["manifest"]["status"] == status
    assert data["manifest"]["provenance"]["procedure_config"]["relative_width"] == epsilon
    assert data["outcome"]["interval"] is not None
    assert data["manifest"]["cost"] == (50 if status == "completed" else 60)


def test_sts_relative_real_cli_records_calibration_and_initial_checkpoint(tmp_path):
    path = write_campaign_plans(
        CampaignPlansConfig(1, SamplingPlanConfig("mc", 300, 2026)), tmp_path / "plans"
    )[0]
    output = tmp_path / "sts"
    result = subprocess.run(
        [
            "sandbox-aero",
            "run-online-campaign",
            "--input-csv",
            str(path),
            "--output-dir",
            str(output),
            "--procedure",
            "sts_relative",
            "--relative-epsilon",
            "0.02",
            "--beta",
            "0.725",
            "--n-max",
            "300",
            "--code-revision",
            "test-dirty",
        ],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    data = load_campaign_result_files(output)
    settings = data["manifest"]["provenance"]["procedure_config"]
    assert settings["batch_count"] == 10 and settings["critical_value"] == 3.45
    assert settings["first_checkpoint"] == 230
    assert data["events"][0]["fulfilled"] == 230
    assert all(e["fulfilled"] == 10 for e in data["events"][1:])
    if data["manifest"]["status"] == "completed":
        avg = data["outcome"]["estimate"]
        assert data["outcome"]["interval"] == pytest.approx([avg * 0.98, avg * 1.02])
    else:
        assert data["manifest"]["status"] == "n_max_reached"
        assert data["outcome"]["interval"] is None


@pytest.mark.parametrize("method", ["confirmed_fwci", "asapy_relative_change"])
def test_local_online_baselines_real_cli_export_resolved_settings(tmp_path, method):
    path = write_campaign_plans(
        CampaignPlansConfig(1, SamplingPlanConfig("mc", 60, 2026)), tmp_path / "plans"
    )[0]
    output = tmp_path / method
    result = subprocess.run(
        [
            "sandbox-aero",
            "run-online-campaign",
            "--input-csv",
            str(path),
            "--output-dir",
            str(output),
            "--procedure",
            method,
            "--n-min",
            "10",
            "--batch-size",
            "5",
            "--relative-epsilon",
            "1",
            "--k-confirm",
            "2",
            "--asapy-threshold",
            "1",
            "--n-max",
            "60",
            "--code-revision",
            "test-dirty",
        ],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    data = load_campaign_result_files(output)
    assert data["manifest"]["status"] == "completed"
    settings = data["manifest"]["provenance"]["procedure_config"]
    assert settings["n_min"] == 10 and settings["batch_size"] == 5
    if method == "confirmed_fwci":
        assert settings["k_confirm"] == 2 and data["manifest"]["cost"] == 15
        assert data["outcome"]["stop_reason"] == "confirmed_fwci_reached"
    else:
        assert settings["asapy_threshold"] == 1
        assert data["outcome"]["stop_reason"] == "asapy_relative_change_reached"
    assert data["outcome"]["interval"] is not None


def test_online_cli_rejects_invalid_csv_without_outputs(tmp_path):
    path = tmp_path / "bad.csv"
    path.write_text("sample_id,seed\n1,2\n")
    output = tmp_path / "online"
    result = subprocess.run(
        [
            "sandbox-aero",
            "run-online-campaign",
            "--input-csv",
            str(path),
            "--output-dir",
            str(output),
            "--procedure",
            "naive_fwci",
            "--n-max",
            "10",
            "--code-revision",
            "test",
        ],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 2
    assert not output.exists()


def test_online_composition_does_not_load_legacy_modules_or_plotting():
    probe = "import sys, sandbox_aero.online_cli; print(' '.join(sys.modules))"
    loaded = subprocess.run(
        [sys.executable, "-c", probe], check=True, capture_output=True, text=True
    ).stdout.split()

    assert not [m for m in loaded if m.startswith("matplotlib")]
    assert not {
        "sandbox_aero.experiments.batch_execution",
        "sandbox_aero.experiments.reference_comparison",
        "sandbox_aero.experiments.stopping_comparison",
        "sandbox_aero.reporting.package",
    } & set(loaded)
