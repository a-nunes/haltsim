import json
import os

import pandas as pd
import pytest

from sandbox_aero.experiments.reference_comparison import (
    REFERENCE_COMPARISON_COLUMNS,
    REFERENCE_SUMMARY_COLUMNS,
    ReferenceComparisonConfig,
    build_reference_comparison,
)
from sandbox_aero.reporting.contracts import PACKAGE_MODE_SMOKE, ArticlePackageConfig
from sandbox_aero.reporting.crosswalk import (
    ARTIFACT_KEY_FIGURE_1,
    ARTIFACT_KEY_MANIFEST,
    ARTIFACT_KEY_REFERENCE_COMPARISON,
    ARTIFACT_KEY_REFERENCE_SUMMARY,
    build_default_artifact_path_map,
    build_exhibit_crosswalk,
)
from sandbox_aero.reporting.manifest import MANIFEST_FIELDS, build_package_manifest
from sandbox_aero.reporting.tables import (
    build_experimental_configuration_table,
    build_method_comparison_table,
)
from sandbox_aero.sampling import SamplingRange
from sandbox_aero.scenarios.route_scenario import DEFAULT_SCENARIO_LABEL


def make_config(tmp_path):
    return ArticlePackageConfig(
        run_id="manifest_run",
        package_mode=PACKAGE_MODE_SMOKE,
        output_root=tmp_path / "article_ready",
        sample_count=8,
        batch_size=4,
        reference_sample_count=16,
        campaign_seed=2027,
        reference_seed=3027,
        n_min=4,
        k_confirm=3,
        relative_epsilon=0.03,
        asapy_threshold=0.01,
        fixed_budget=8,
        altitude_range=SamplingRange(lower=12_000.0, upper=30_000.0),
        speed_range=SamplingRange(lower=360.0, upper=520.0),
        primary_figure_variant="method_cost_error_comparison",
    )


def make_reference_summary_frame():
    rows = []
    for method in ("lhs", "mc"):
        rows.append(
            {
                "reference_id": f"empirical_{method}_n16_seed3027",
                "reference_mode": PACKAGE_MODE_SMOKE,
                "reference_kind": "empirical_high_sampling_approximation",
                "reference_sampling_method": method,
                "n_ref": 16,
                "reference_seed": 3027,
                "altitude_min_ft": 12_000.0,
                "altitude_max_ft": 30_000.0,
                "speed_min_kt": 360.0,
                "speed_max_kt": 520.0,
                "reference_mean_fuel_consumed": 1000.0,
                "reference_min_fuel_consumed": 900.0,
                "reference_best_sample_id": 1,
                "reference_best_altitude_ft": 24_000.0,
                "reference_best_speed_kt": 430.0,
            }
        )
    return pd.DataFrame(rows, columns=REFERENCE_SUMMARY_COLUMNS)


def make_reference_comparison_frame():
    row = {column: None for column in REFERENCE_COMPARISON_COLUMNS}
    row.update(
        {
            "sampling_method": "lhs",
            "evaluation_mode": "operational_stop",
            "stopping_method": "confirmed_fwci",
            "method_role": "recommended_initial_operational_criterion",
            "final_state": "n_max_reached",
            "stop_reason": "n_max_reached",
            "samples_used": 8,
            "batches_used": 2,
            "final_mean_estimate": 1001.0,
            "ci_lower": 990.0,
            "ci_upper": 1012.0,
            "ci_half_width": 11.0,
            "relative_half_width": 0.011,
            "relative_change": 0.002,
            "confirmation_count": 0,
            "confidence_level": 0.95,
            "relative_epsilon": 0.03,
            "asapy_threshold": 0.01,
            "n_min": 4,
            "n_max": 8,
            "k_confirm": 3,
            "reference_id": "empirical_lhs_n16_seed3027",
            "reference_mode": PACKAGE_MODE_SMOKE,
            "reference_kind": "empirical_high_sampling_approximation",
            "reference_sampling_method": "lhs",
            "n_ref": 16,
            "campaign_mean_fuel_consumed": 1001.0,
            "reference_mean_fuel_consumed": 1000.0,
            "reference_error": 1.0,
            "reference_absolute_error": 1.0,
            "campaign_min_fuel_consumed": 900.0,
            "reference_min_fuel_consumed": 899.0,
            "minimum_fuel_error": 1.0,
            "minimum_fuel_absolute_error": 1.0,
            "campaign_best_altitude_ft": 24_000.0,
            "campaign_best_speed_kt": 430.0,
            "reference_best_altitude_ft": 25_000.0,
            "reference_best_speed_kt": 440.0,
            "best_region_distance": 0.05,
            "cost_reduction": 0.5,
        }
    )
    return pd.DataFrame([row], columns=REFERENCE_COMPARISON_COLUMNS)


def test_manifest_includes_required_schema_and_run_context(tmp_path):
    config = make_config(tmp_path)
    manifest = build_package_manifest(config)

    assert tuple(manifest) == MANIFEST_FIELDS
    assert manifest["run_id"] == config.run_id
    assert manifest["package_mode"] == PACKAGE_MODE_SMOKE
    assert manifest["created_by"].startswith("sandbox-aero ")
    assert manifest["scenario_label"] == DEFAULT_SCENARIO_LABEL
    assert manifest["scenario_kind"] == "simplified synthetic stochastic route bench"
    assert manifest["route_distance_nm"] == 150.0
    assert manifest["altitude_range_ft"] == {
        "lower": 12_000.0,
        "upper": 30_000.0,
        "unit": "ft",
    }
    assert manifest["speed_range_kt"] == {
        "lower": 360.0,
        "upper": 520.0,
        "unit": "kt",
    }
    assert manifest["sampling_methods"] == ["lhs", "mc"]
    assert [row["method"] for row in manifest["stopping_methods"]] == [
        "fixed_budget",
        "naive_fwci",
        "confirmed_fwci",
        "asapy_relative_change",
    ]
    assert manifest["evaluation_modes"] == ["replay", "operational_stop"]
    assert manifest["reference_mode"] == PACKAGE_MODE_SMOKE
    assert manifest["reference_sample_count"] == config.reference_sample_count
    assert manifest["campaign_seed"] == config.campaign_seed
    assert manifest["reference_seed"] == config.reference_seed
    assert "method offsets" in manifest["seed_policy"]
    assert manifest["batch_size"] == config.batch_size
    assert manifest["n_min"] == config.n_min
    assert manifest["n_max"] == config.sample_count
    assert manifest["k_confirm"] == config.k_confirm
    assert manifest["fixed_budget"] == config.fixed_budget
    assert manifest["primary_metric"] == "fuel_consumed"
    assert "best_region_distance" in manifest["auxiliary_metric"]
    assert manifest["primary_figure_variant"] == config.primary_figure_variant
    assert manifest["missing_artifacts"] == []
    assert [row["exhibit_id"] for row in manifest["required_exhibits"]] == [
        "table_1",
        "table_2",
        "figure_1",
        "figure_2",
        "figure_3",
    ]


def test_manifest_preserves_relative_epsilon_and_asapy_threshold_as_distinct_fields(tmp_path):
    manifest = build_package_manifest(make_config(tmp_path))

    assert manifest["relative_epsilon"] == 0.03
    assert manifest["asapy_threshold"] == 0.01
    assert manifest["relative_epsilon"] != manifest["asapy_threshold"]
    assert any(
        "not semantically equivalent" in caveat for caveat in manifest["methodology_caveats"]
    )


def test_manifest_marks_missing_artifacts_empty_only_when_all_required_paths_are_represented(
    tmp_path,
):
    config = make_config(tmp_path)
    complete_manifest = build_package_manifest(config)
    paths = build_default_artifact_path_map()
    paths.pop(ARTIFACT_KEY_MANIFEST)
    paths.pop(ARTIFACT_KEY_FIGURE_1)
    incomplete_manifest = build_package_manifest(config, artifact_paths=paths)

    assert complete_manifest["missing_artifacts"] == []
    assert incomplete_manifest["missing_artifacts"] == [
        "manifest.json",
        "figures/figure_1_conceptual_scenario.pdf",
    ]
    assert "manifest.json" not in incomplete_manifest["produced_files"]
    figure_1 = next(
        exhibit
        for exhibit in incomplete_manifest["required_exhibits"]
        if exhibit["exhibit_id"] == "figure_1"
    )
    assert figure_1["represented"] is False


def test_manifest_is_json_serializable_without_custom_encoders(tmp_path):
    manifest = build_package_manifest(make_config(tmp_path))

    encoded = json.dumps(manifest, sort_keys=True)
    decoded = json.loads(encoded)

    assert decoded["run_id"] == "manifest_run"
    assert decoded["produced_files"][0] == "manifest.json"
    assert isinstance(decoded["altitude_range_ft"], dict)


def test_manifest_preserves_safe_methodology_caveats_and_mode_label(tmp_path):
    manifest = build_package_manifest(make_config(tmp_path), caveats=("custom caveat",))
    caveat_text = " ".join(manifest["methodology_caveats"]).lower()

    assert "simplified synthetic" in caveat_text
    assert "not a high-fidelity" in caveat_text
    assert "nominal coverage is not claimed" in caveat_text
    assert "smoke package mode" in caveat_text
    assert "custom caveat" in caveat_text
    assert "real asapy" not in caveat_text


def test_manifest_validates_optional_table_context_when_provided(tmp_path):
    config = make_config(tmp_path)
    table_1 = build_experimental_configuration_table(config)
    table_2 = build_method_comparison_table(make_reference_comparison_frame())

    manifest = build_package_manifest(
        config,
        table_1=table_1,
        table_2=table_2,
        reference_summary=make_reference_summary_frame(),
        reference_comparison=make_reference_comparison_frame(),
    )

    assert manifest["run_id"] == config.run_id

    with pytest.raises(ValueError, match="table_1.*section"):
        build_package_manifest(config, table_1=table_1.drop(columns=["section"]))
    with pytest.raises(ValueError, match="table_2.*samples_used"):
        build_package_manifest(config, table_2=table_2.drop(columns=["samples_used"]))
    with pytest.raises(ValueError, match="reference_summary.*DataFrame"):
        build_package_manifest(config, reference_summary=object())


def test_manifest_and_crosswalk_consume_realistic_table_and_reference_context_without_writing(
    tmp_path,
    monkeypatch,
):
    monkeypatch.chdir(tmp_path)
    before_entries = set(os.listdir(tmp_path))
    article_config = ArticlePackageConfig(
        run_id="manifest_integration_smoke",
        package_mode=PACKAGE_MODE_SMOKE,
        output_root=tmp_path / "article_ready",
        sample_count=6,
        batch_size=3,
        reference_sample_count=12,
        n_min=3,
        relative_epsilon=0.03,
        asapy_threshold=0.01,
    )
    comparison_config = ReferenceComparisonConfig(
        sample_count=article_config.sample_count,
        batch_size=article_config.batch_size,
        campaign_seed=article_config.campaign_seed,
        reference_sample_count=article_config.reference_sample_count,
        reference_seed=article_config.reference_seed,
        reference_mode=PACKAGE_MODE_SMOKE,
        sampling_methods=article_config.sampling_methods,
        confidence_level=article_config.confidence_level,
        relative_epsilon=article_config.relative_epsilon,
        n_min=article_config.n_min,
        k_confirm=article_config.k_confirm,
        asapy_threshold=article_config.asapy_threshold,
        fixed_budget=article_config.fixed_budget,
        altitude_range=article_config.altitude_range,
        speed_range=article_config.speed_range,
    )

    reference_result = build_reference_comparison(comparison_config)
    table_1 = build_experimental_configuration_table(article_config)
    table_2 = build_method_comparison_table(reference_result.reference_comparison)
    manifest = build_package_manifest(
        article_config,
        table_1=table_1,
        table_2=table_2,
        reference_summary=reference_result.reference_summary,
        reference_comparison=reference_result.reference_comparison,
    )
    crosswalk = build_exhibit_crosswalk(article_config)

    after_entries = set(os.listdir(tmp_path))
    assert after_entries == before_entries == set()
    assert manifest["missing_artifacts"] == []
    assert len(crosswalk) == 5
    assert not (tmp_path / "manifest.json").exists()
    assert not (tmp_path / "crosswalk.csv").exists()
    assert not (tmp_path / "outputs").exists()
    assert not (tmp_path / "article_ready").exists()


def test_manifest_accepts_absolute_artifact_paths_inside_package_dir(tmp_path):
    config = make_config(tmp_path)
    paths = build_default_artifact_path_map()
    paths[ARTIFACT_KEY_REFERENCE_SUMMARY] = (
        config.package_dir / paths[ARTIFACT_KEY_REFERENCE_SUMMARY]
    )
    paths[ARTIFACT_KEY_REFERENCE_COMPARISON] = (
        config.package_dir / paths[ARTIFACT_KEY_REFERENCE_COMPARISON]
    )

    manifest = build_package_manifest(config, artifact_paths=paths)

    assert manifest["missing_artifacts"] == []
    assert "data/reference_summary.csv" in manifest["produced_files"]


def test_manifest_rejects_invalid_artifact_path_context(tmp_path):
    config = make_config(tmp_path)
    paths = build_default_artifact_path_map()
    paths[ARTIFACT_KEY_REFERENCE_SUMMARY] = "../reference_summary.csv"

    with pytest.raises(ValueError, match="parent-directory"):
        build_package_manifest(config, artifact_paths=paths)

    paths = build_default_artifact_path_map()
    paths[ARTIFACT_KEY_REFERENCE_SUMMARY] = tmp_path / "outside.csv"
    with pytest.raises(ValueError, match="inside package_dir"):
        build_package_manifest(config, artifact_paths=paths)
