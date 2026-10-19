import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from sandbox_aero.experiments.procedure_execution import SampleInput
from sandbox_aero.sampling import SamplingPlanConfig, generate_sampling_plan
from sandbox_aero.scenarios.route_execution import RoutePayload, execute_route_sample

SCRIPT_PATH = (
    Path(__file__).resolve().parents[2] / "repro" / "sige-2026" / "run_empirical_coverage_study.py"
)
SCRIPT_SPEC = importlib.util.spec_from_file_location("run_empirical_coverage_study", SCRIPT_PATH)
assert SCRIPT_SPEC is not None
coverage_study = importlib.util.module_from_spec(SCRIPT_SPEC)
sys.modules[SCRIPT_SPEC.name] = coverage_study
assert SCRIPT_SPEC.loader is not None
SCRIPT_SPEC.loader.exec_module(coverage_study)

CAMPAIGN_RESULT_COLUMNS = coverage_study.CAMPAIGN_RESULT_COLUMNS
COVERAGE_ANALYSIS_COLUMNS = coverage_study.COVERAGE_ANALYSIS_COLUMNS
REFERENCE_RESULTS_FILENAME = coverage_study.REFERENCE_RESULTS_FILENAME
COVERAGE_ANALYSIS_FILENAME = coverage_study.COVERAGE_ANALYSIS_FILENAME
CAMPAIGN_RESULTS_FILENAME = coverage_study.CAMPAIGN_RESULTS_FILENAME
EVALUATION_MODE_OPERATIONAL_STOP = coverage_study.EVALUATION_MODE_OPERATIONAL_STOP
EmpiricalCoverageStudyConfig = coverage_study.EmpiricalCoverageStudyConfig
build_campaign_results = coverage_study.build_campaign_results
build_coverage_analysis = coverage_study.build_coverage_analysis
build_empirical_coverage_study = coverage_study.build_empirical_coverage_study
build_lhs_reference = coverage_study.build_lhs_reference
write_study_outputs = coverage_study.write_study_outputs


@pytest.mark.parametrize("sampling_method", ["lhs", "mc"])
def test_vectorized_responses_match_the_online_route_executor(sampling_method):
    plan = generate_sampling_plan(
        SamplingPlanConfig(sampling_method=sampling_method, sample_count=9, seed=2026)
    )

    vectorized = coverage_study._build_vectorized_sample_results(plan, 3)

    online = [
        execute_route_sample(
            SampleInput(
                1,
                2026,
                int(row.sample_id),
                int(row.seed),
                RoutePayload(row.altitude_ft, row.speed_kt),
            )
        ).response
        for row in plan.itertuples()
    ]
    np.testing.assert_allclose(vectorized["fuel_consumed"], online, rtol=1e-12, atol=0)


def make_smoke_config(**overrides) -> EmpiricalCoverageStudyConfig:
    kwargs = {
        "campaign_count": 2,
        "reference_sample_count": 12,
        "sample_count": 12,
        "fixed_budget": 12,
        "n_min": 6,
        "batch_size": 3,
        "campaign_seed_start": 2026,
        "reference_seed": 3026,
    }
    kwargs.update(overrides)
    return EmpiricalCoverageStudyConfig(**kwargs)


def test_lhs_reference_is_deterministic_and_uses_shared_lhs_label():
    config = make_smoke_config(reference_sample_count=9)

    first = build_lhs_reference(config)
    second = build_lhs_reference(config)

    assert first == second
    assert first.reference_id == "empirical_lhs_n9_seed3026"
    assert first.reference_sampling_method == "lhs"
    assert first.reference_sample_count == 9
    assert first.reference_mean_fuel_consumed > 0
    assert first.reference_min_fuel_consumed > 0


def test_study_preserves_every_reference_observation_and_summary():
    config = make_smoke_config(reference_sample_count=9)

    result = build_empirical_coverage_study(config)
    fuel_values = result.reference_results["fuel_consumed"]

    assert len(result.reference_results) == 9
    assert set(result.reference_results["sampling_method"]) == {"lhs"}
    assert result.reference_truth.reference_mean_fuel_consumed == pytest.approx(fuel_values.mean())
    assert result.reference_truth.reference_min_fuel_consumed == pytest.approx(fuel_values.min())


def test_campaign_results_have_expected_operational_stop_rows_and_reference_metrics():
    config = make_smoke_config(campaign_count=3)
    reference_truth = build_lhs_reference(config)

    campaign_results = build_campaign_results(config, reference_truth)

    assert list(campaign_results.columns) == list(CAMPAIGN_RESULT_COLUMNS)
    assert len(campaign_results) == 3 * 2 * 4
    assert set(campaign_results["sampling_method"]) == {"lhs", "mc"}
    assert set(campaign_results["stopping_method"]) == {
        "fixed_budget",
        "naive_fwci",
        "confirmed_fwci",
        "asapy_relative_change",
    }
    assert set(campaign_results["evaluation_mode"]) == {EVALUATION_MODE_OPERATIONAL_STOP}
    assert set(campaign_results["reference_sampling_method"]) == {"lhs"}
    assert set(campaign_results["reference_sample_count"]) == {config.reference_sample_count}
    assert campaign_results["ci_contains_reference_mean"].dtype == bool
    assert campaign_results["precision_target_met"].dtype == bool
    assert campaign_results["coverage_and_precision_met"].dtype == bool
    assert campaign_results["reference_absolute_error"].ge(0).all()
    assert campaign_results["samples_used"].between(config.n_min, config.sample_count).all()


def test_coverage_analysis_has_one_row_per_sampling_method_and_stopping_method():
    config = make_smoke_config(campaign_count=3)
    result = build_empirical_coverage_study(config)

    analysis = result.coverage_analysis

    assert list(analysis.columns) == list(COVERAGE_ANALYSIS_COLUMNS)
    assert len(analysis) == 2 * 4
    assert set(analysis["sampling_method"]) == {"lhs", "mc"}
    assert set(analysis["stopping_method"]) == {
        "fixed_budget",
        "naive_fwci",
        "confirmed_fwci",
        "asapy_relative_change",
    }
    assert set(analysis["campaign_count"]) == {3}
    assert analysis["ci_contains_reference_mean_rate"].between(0, 1).all()
    assert analysis["precision_target_met_rate"].between(0, 1).all()
    assert analysis["coverage_and_precision_met_rate"].between(0, 1).all()
    assert analysis["n_max_reached_rate"].between(0, 1).all()


def test_coverage_analysis_rejects_missing_required_campaign_columns():
    config = make_smoke_config()
    result = build_empirical_coverage_study(config)

    with pytest.raises(ValueError, match="campaign_results.*reference_error"):
        build_coverage_analysis(result.campaign_results.drop(columns=["reference_error"]))


def test_write_study_outputs_writes_three_csvs_under_tmp_path(tmp_path):
    output_dir = tmp_path / "coverage_outputs"
    config = make_smoke_config(output_dir=output_dir)
    result = build_empirical_coverage_study(config)

    paths = write_study_outputs(result, config)

    assert paths.reference_results_csv == output_dir / REFERENCE_RESULTS_FILENAME
    assert paths.campaign_results_csv == output_dir / CAMPAIGN_RESULTS_FILENAME
    assert paths.coverage_analysis_csv == output_dir / COVERAGE_ANALYSIS_FILENAME
    assert paths.reference_results_csv.exists()
    assert paths.campaign_results_csv.exists()
    assert paths.coverage_analysis_csv.exists()
    written_reference = pd.read_csv(paths.reference_results_csv)
    written_campaigns = pd.read_csv(paths.campaign_results_csv)
    written_analysis = pd.read_csv(paths.coverage_analysis_csv)
    assert len(written_reference) == config.reference_sample_count
    assert len(written_campaigns) == 2 * 2 * 4
    assert len(written_analysis) == 2 * 4

    with pytest.raises(FileExistsError, match="already exists"):
        write_study_outputs(result, config)

    write_study_outputs(result, config, overwrite=True)


FIXTURES = Path(__file__).resolve().parent / "fixtures"
REDUCED_CONFIG = {"campaign_count": 4, "reference_sample_count": 200}


def _assert_reproduced(actual: pd.DataFrame, expected: pd.DataFrame) -> None:
    pd.testing.assert_frame_equal(
        actual.reset_index(drop=True),
        expected.reset_index(drop=True),
        check_dtype=False,
        check_exact=False,
        rtol=1e-12,
        atol=0,
    )


def test_reduced_study_reproduces_lhs_reference_rows():
    _, reference = coverage_study.build_lhs_reference_evidence(
        EmpiricalCoverageStudyConfig(**REDUCED_CONFIG)
    )

    _assert_reproduced(reference, pd.read_csv(FIXTURES / "sige_reduced_reference.csv"))


def test_reduced_study_reproduces_published_criteria_decisions():
    # AsaPy-inspired is excluded: its rule changed after publication (decision of 2026-10-19).
    expected = pd.read_csv(FIXTURES / "sige_reduced_campaigns.csv")
    frames = []
    for relative_epsilon in (0.02, 0.018):
        campaigns = build_empirical_coverage_study(
            EmpiricalCoverageStudyConfig(**REDUCED_CONFIG, relative_epsilon=relative_epsilon)
        ).campaign_results
        frames.append(campaigns.loc[campaigns["stopping_method"] != "asapy_relative_change"])

    _assert_reproduced(pd.concat(frames).loc[:, expected.columns], expected)
