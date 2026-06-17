import os
import sys

import pandas as pd
import pytest

from sandbox_aero.experiments.reference_comparison import (
    REFERENCE_COMPARISON_COLUMNS,
    ReferenceComparisonConfig,
    build_reference_comparison,
)
from sandbox_aero.reporting import PACKAGE_MODE_SMOKE, ArticlePackageConfig
from sandbox_aero.reporting.tables import (
    EXPERIMENTAL_CONFIGURATION_TABLE_COLUMNS,
    METHOD_COMPARISON_TABLE_COLUMNS,
    build_experimental_configuration_table,
    build_method_comparison_table,
)
from sandbox_aero.sampling import SamplingRange
from sandbox_aero.stopping import (
    FINAL_STATE_N_MAX_REACHED,
    METHOD_ROLE_BASELINE,
    STOP_REASON_N_MAX_REACHED,
    STOPPING_METHOD_FIXED_BUDGET,
)

REQUIRED_TABLE_1_ITEMS = {
    "scenario_label",
    "scenario_kind",
    "route_distance_nm",
    "altitude_range_ft",
    "speed_range_kt",
    "uncertainty_sources",
    "primary_metric",
    "auxiliary_metrics",
    "sampling_methods",
    "stopping_methods",
    "empirical_reference_mode",
    "empirical_reference_sample_count",
    "confidence_level",
    "relative_epsilon",
    "batch_size",
    "n_min",
    "n_max",
    "k_confirm",
    "asapy_threshold",
    "safe_scenario_language",
}


def make_smoke_article_config(tmp_path):
    return ArticlePackageConfig(
        run_id="table_smoke",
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
    )


def make_reference_comparison_frame(**overrides):
    row = {column: None for column in REFERENCE_COMPARISON_COLUMNS}
    row.update(
        {
            "sampling_method": "lhs",
            "evaluation_mode": "operational_stop",
            "stopping_method": STOPPING_METHOD_FIXED_BUDGET,
            "method_role": METHOD_ROLE_BASELINE,
            "final_state": FINAL_STATE_N_MAX_REACHED,
            "stop_reason": STOP_REASON_N_MAX_REACHED,
            "samples_used": 10,
            "batches_used": 2,
            "final_mean_estimate": 1001.0,
            "ci_lower": 990.0,
            "ci_upper": 1012.0,
            "ci_half_width": 11.0,
            "relative_half_width": 0.011,
            "relative_change": 0.002,
            "confirmation_count": 0,
            "confidence_level": 0.95,
            "relative_epsilon": 0.02,
            "asapy_threshold": 0.02,
            "n_min": 4,
            "n_max": 10,
            "k_confirm": 2,
            "reference_id": "empirical_lhs_n100_seed3026",
            "reference_mode": "smoke",
            "reference_kind": "empirical_high_sampling_approximation",
            "reference_sampling_method": "lhs",
            "n_ref": 100,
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
            "cost_reduction": 0.90,
        }
    )
    row.update(overrides)
    return pd.DataFrame([row], columns=REFERENCE_COMPARISON_COLUMNS)


def values_by_item(table):
    return table.set_index("item")["value"].to_dict()


def test_experimental_configuration_table_returns_required_rows_and_stable_columns(tmp_path):
    table = build_experimental_configuration_table(make_smoke_article_config(tmp_path))

    assert list(table.columns) == list(EXPERIMENTAL_CONFIGURATION_TABLE_COLUMNS)
    assert table["item"].to_list() == [
        "scenario_label",
        "scenario_kind",
        "route_distance_nm",
        "altitude_range_ft",
        "speed_range_kt",
        "uncertainty_sources",
        "primary_metric",
        "auxiliary_metrics",
        "sampling_methods",
        "stopping_methods",
        "empirical_reference_mode",
        "empirical_reference_sample_count",
        "confidence_level",
        "relative_epsilon",
        "batch_size",
        "n_min",
        "n_max",
        "k_confirm",
        "asapy_threshold",
        "safe_scenario_language",
    ]
    assert REQUIRED_TABLE_1_ITEMS == set(table["item"])


def test_experimental_configuration_table_preserves_configured_values(tmp_path):
    config = make_smoke_article_config(tmp_path)
    table_values = values_by_item(build_experimental_configuration_table(config))

    assert table_values["route_distance_nm"] == 150.0
    assert table_values["altitude_range_ft"] == "12000 to 30000 ft"
    assert table_values["speed_range_kt"] == "360 to 520 kt"
    assert table_values["sampling_methods"] == "lhs; mc"
    assert "fixed_budget" in table_values["stopping_methods"]
    assert "confirmed_fwci" in table_values["stopping_methods"]
    assert "asapy_relative_change" in table_values["stopping_methods"]
    assert table_values["empirical_reference_mode"] == PACKAGE_MODE_SMOKE
    assert table_values["empirical_reference_sample_count"] == config.reference_sample_count
    assert table_values["confidence_level"] == config.confidence_level
    assert table_values["relative_epsilon"] == config.relative_epsilon
    assert table_values["batch_size"] == config.batch_size
    assert table_values["n_min"] == config.n_min
    assert table_values["n_max"] == config.sample_count
    assert table_values["k_confirm"] == config.k_confirm
    assert table_values["asapy_threshold"] == config.asapy_threshold


def test_experimental_configuration_table_uses_conservative_scenario_language(tmp_path):
    table = build_experimental_configuration_table(make_smoke_article_config(tmp_path))
    combined_text = " ".join(str(value) for value in table.to_numpy().ravel())
    lowered_text = combined_text.lower()

    assert "simplified" in lowered_text
    assert "synthetic" in lowered_text
    assert "bench" in lowered_text
    assert "high-fidelity" not in lowered_text
    assert "high fidelity" not in lowered_text
    assert "real asapy" not in lowered_text
    assert "validated-aircraft" not in lowered_text
    assert "validated aircraft" not in lowered_text
    assert " asa " not in combined_text


def test_experimental_configuration_table_rejects_non_config_input():
    with pytest.raises(ValueError, match="ArticlePackageConfig"):
        build_experimental_configuration_table(object())


def test_method_comparison_table_returns_stable_column_order_from_reference_comparison():
    source = make_reference_comparison_frame()

    table = build_method_comparison_table(source)

    assert list(table.columns) == list(METHOD_COMPARISON_TABLE_COLUMNS)
    assert len(table) == 1


def test_method_comparison_table_preserves_required_reference_and_stopping_fields():
    source = make_reference_comparison_frame(
        sampling_method="mc",
        samples_used=12,
        batches_used=3,
        cost_reduction=0.88,
        relative_half_width=0.017,
        reference_error=-2.5,
        reference_absolute_error=2.5,
        minimum_fuel_error=4.0,
        best_region_distance=0.125,
        reference_mode="development",
        n_ref=200,
    )

    row = build_method_comparison_table(source).iloc[0].to_dict()

    assert row == {
        "sampling_method": "mc",
        "stopping_method": STOPPING_METHOD_FIXED_BUDGET,
        "method_role": METHOD_ROLE_BASELINE,
        "samples_used": 12,
        "batches_used": 3,
        "cost_reduction": 0.88,
        "relative_half_width": 0.017,
        "reference_error": -2.5,
        "reference_absolute_error": 2.5,
        "minimum_fuel_error": 4.0,
        "best_region_distance": 0.125,
        "stop_reason": STOP_REASON_N_MAX_REACHED,
        "final_state": FINAL_STATE_N_MAX_REACHED,
        "reference_mode": "development",
        "n_ref": 200,
    }


def test_method_comparison_table_preserves_n_max_reached_without_success_label():
    table = build_method_comparison_table(make_reference_comparison_frame())
    row_values = set(table.iloc[0].astype(str))

    assert table.loc[0, "final_state"] == FINAL_STATE_N_MAX_REACHED
    assert table.loc[0, "stop_reason"] == STOP_REASON_N_MAX_REACHED
    assert "converged" not in row_values
    assert "success" not in row_values


def test_method_comparison_table_validates_full_reference_comparison_schema():
    source = make_reference_comparison_frame().loc[:, METHOD_COMPARISON_TABLE_COLUMNS]

    with pytest.raises(ValueError, match="reference_comparison.*evaluation_mode"):
        build_method_comparison_table(source)


def test_method_comparison_table_rejects_missing_required_columns_and_empty_inputs():
    source = make_reference_comparison_frame().drop(columns=["reference_error"])

    with pytest.raises(ValueError, match="reference_comparison.*reference_error"):
        build_method_comparison_table(source)

    with pytest.raises(ValueError, match="reference_comparison must not be empty"):
        build_method_comparison_table(
            make_reference_comparison_frame().iloc[0:0].copy()
        )


def test_method_comparison_table_rejects_non_dataframe_input():
    with pytest.raises(ValueError, match="pandas DataFrame"):
        build_method_comparison_table(object())


def test_table_builders_consume_real_reference_comparison_without_writing_files(
    tmp_path,
    monkeypatch,
):
    monkeypatch.chdir(tmp_path)
    sys.modules.pop("sandbox_aero.cli", None)
    before_entries = set(os.listdir(tmp_path))
    article_config = ArticlePackageConfig(
        run_id="integration_smoke",
        package_mode=PACKAGE_MODE_SMOKE,
        output_root=tmp_path / "article_ready",
        sample_count=6,
        batch_size=3,
        reference_sample_count=12,
        n_min=3,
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

    after_entries = set(os.listdir(tmp_path))
    assert after_entries == before_entries == set()
    assert not (tmp_path / "outputs").exists()
    assert not (tmp_path / "article_ready").exists()
    assert "sandbox_aero.cli" not in sys.modules
    assert not table_1.empty
    assert not table_2.empty
    assert list(table_2.columns) == list(METHOD_COMPARISON_TABLE_COLUMNS)
    assert set(table_2["sampling_method"]) == {"lhs", "mc"}
    assert FINAL_STATE_N_MAX_REACHED in set(table_2["final_state"])
