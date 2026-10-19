import matplotlib
import pandas as pd
import pytest

from sandbox_aero.reporting.contracts import (
    CONCEPTUAL_SCENARIO_FIGURE_FILENAME,
    EXPERIMENTAL_CYCLE_FIGURE_FILENAME,
    PACKAGE_MODE_SMOKE,
    PRIMARY_FIGURE_VARIANT_METHOD_COST_ERROR_COMPARISON,
    PRIMARY_FIGURE_VARIANT_RELATIVE_HALF_WIDTH_CONVERGENCE,
    PRIMARY_RESULT_FIGURE_FILENAME,
    REQUIRED_FIGURE_FILENAMES,
    ArticlePackageConfig,
)
from sandbox_aero.reporting.figures import (
    FIGURE_ID_PRIMARY_RESULT,
    FIGURE_TEXT_LABELS_BY_ID,
    PRIMARY_RESULT_FIELDS_BY_VARIANT,
    build_conceptual_scenario_figure,
    build_experimental_cycle_figure,
    build_primary_result_figure,
    build_required_article_figures,
    primary_result_fields_for_variant,
)
from sandbox_aero.reporting.tables import METHOD_COMPARISON_TABLE_COLUMNS


def make_config(
    tmp_path,
    *,
    primary_figure_variant=PRIMARY_FIGURE_VARIANT_RELATIVE_HALF_WIDTH_CONVERGENCE,
):
    return ArticlePackageConfig(
        run_id="figure_run",
        package_mode=PACKAGE_MODE_SMOKE,
        output_root=tmp_path / "article_ready",
        sample_count=8,
        batch_size=4,
        reference_sample_count=16,
        n_min=4,
        relative_epsilon=0.03,
        asapy_threshold=0.01,
        fixed_budget=8,
        primary_figure_variant=primary_figure_variant,
    )


def make_method_comparison_frame():
    rows = [
        {
            "sampling_method": "lhs",
            "stopping_method": "confirmed_fwci",
            "method_role": "recommended_initial_operational_criterion",
            "samples_used": 8,
            "batches_used": 2,
            "cost_reduction": 0.5,
            "relative_half_width": 0.018,
            "reference_error": 1.2,
            "reference_absolute_error": 1.2,
            "minimum_fuel_error": 0.8,
            "best_region_distance": 0.05,
            "stop_reason": "n_max_reached",
            "final_state": "n_max_reached",
            "reference_mode": PACKAGE_MODE_SMOKE,
            "n_ref": 16,
        },
        {
            "sampling_method": "mc",
            "stopping_method": "naive_fwci",
            "method_role": "baseline_precision_diagnostic",
            "samples_used": 6,
            "batches_used": 2,
            "cost_reduction": 0.625,
            "relative_half_width": 0.025,
            "reference_error": -2.0,
            "reference_absolute_error": 2.0,
            "minimum_fuel_error": 1.5,
            "best_region_distance": 0.10,
            "stop_reason": "relative_half_width_met",
            "final_state": "stopped",
            "reference_mode": PACKAGE_MODE_SMOKE,
            "n_ref": 16,
        },
    ]
    return pd.DataFrame(rows, columns=METHOD_COMPARISON_TABLE_COLUMNS)


def assert_non_empty_pdf(path):
    assert path.exists()
    assert path.suffix == ".pdf"
    assert path.stat().st_size > 100


def test_conceptual_scenario_figure_writes_deterministic_non_empty_pdf(tmp_path):
    result = build_conceptual_scenario_figure(make_config(tmp_path), tmp_path)

    assert result.filename == CONCEPTUAL_SCENARIO_FIGURE_FILENAME
    assert result.path == tmp_path / CONCEPTUAL_SCENARIO_FIGURE_FILENAME
    assert result.primary_figure_variant is None
    assert "scenario_label" in result.fields_used
    assert_non_empty_pdf(result.path)
    assert sorted(path.name for path in tmp_path.glob("*.pdf")) == [
        CONCEPTUAL_SCENARIO_FIGURE_FILENAME
    ]


def test_experimental_cycle_figure_writes_deterministic_non_empty_pdf(tmp_path):
    result = build_experimental_cycle_figure(make_config(tmp_path), tmp_path)

    assert result.filename == EXPERIMENTAL_CYCLE_FIGURE_FILENAME
    assert result.path == tmp_path / EXPERIMENTAL_CYCLE_FIGURE_FILENAME
    assert "sampling_methods" in result.fields_used
    assert "required_exhibits" in result.fields_used
    assert_non_empty_pdf(result.path)
    assert sorted(path.name for path in tmp_path.glob("*.pdf")) == [
        EXPERIMENTAL_CYCLE_FIGURE_FILENAME
    ]


def test_primary_result_figure_writes_configured_variant_and_source_metadata(tmp_path):
    config = make_config(tmp_path)
    frame = make_method_comparison_frame()

    result = build_primary_result_figure(config, frame, tmp_path)

    assert result.filename == PRIMARY_RESULT_FIGURE_FILENAME
    assert result.path == tmp_path / PRIMARY_RESULT_FIGURE_FILENAME
    assert result.primary_figure_variant == config.primary_figure_variant
    assert result.fields_used == PRIMARY_RESULT_FIELDS_BY_VARIANT[config.primary_figure_variant]
    assert set(result.fields_used).issubset(frame.columns)
    assert_non_empty_pdf(result.path)
    assert sorted(path.name for path in tmp_path.glob("*.pdf")) == [PRIMARY_RESULT_FIGURE_FILENAME]


def test_primary_result_figure_supports_cost_error_variant(tmp_path):
    config = make_config(
        tmp_path,
        primary_figure_variant=PRIMARY_FIGURE_VARIANT_METHOD_COST_ERROR_COMPARISON,
    )

    result = build_primary_result_figure(config, make_method_comparison_frame(), tmp_path)

    assert result.primary_figure_variant == PRIMARY_FIGURE_VARIANT_METHOD_COST_ERROR_COMPARISON
    assert (
        result.fields_used
        == PRIMARY_RESULT_FIELDS_BY_VARIANT[PRIMARY_FIGURE_VARIANT_METHOD_COST_ERROR_COMPARISON]
    )
    assert_non_empty_pdf(result.path)


def test_primary_result_validation_rejects_empty_or_missing_input_data(tmp_path):
    config = make_config(tmp_path)
    frame = make_method_comparison_frame()

    with pytest.raises(ValueError, match="method_comparison must not be empty"):
        build_primary_result_figure(config, frame.iloc[0:0], tmp_path)
    with pytest.raises(
        ValueError,
        match="method_comparison missing required columns: relative_half_width",
    ):
        build_primary_result_figure(config, frame.drop(columns=["relative_half_width"]), tmp_path)
    with pytest.raises(ValueError, match="method_comparison.relative_half_width must be numeric"):
        build_primary_result_figure(
            config,
            frame.assign(relative_half_width=["not_numeric", "0.02"]),
            tmp_path,
        )


def test_primary_result_variant_helper_rejects_unsupported_variant():
    with pytest.raises(ValueError, match="primary_figure_variant must be one of"):
        primary_result_fields_for_variant("unsupported_variant")


def test_figure_text_metadata_uses_conservative_safe_language():
    combined_text = " ".join(
        label.lower() for labels in FIGURE_TEXT_LABELS_BY_ID.values() for label in labels
    )

    forbidden_fragments = (
        "high-fidelity",
        "high fidelity",
        " asa ",
        "real asapy",
        "validated-aircraft",
        "validated aircraft",
        "guaranteed coverage",
    )
    for forbidden_fragment in forbidden_fragments:
        assert forbidden_fragment not in combined_text
    assert "simplified stochastic route bench" in combined_text
    assert "campaign-level flow" in combined_text


def test_all_required_figures_generate_under_requested_directory_only(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    frame = make_method_comparison_frame()

    results = build_required_article_figures(make_config(tmp_path), frame, tmp_path)

    assert tuple(result.filename for result in results) == REQUIRED_FIGURE_FILENAMES
    assert sorted(path.name for path in tmp_path.glob("*.pdf")) == sorted(REQUIRED_FIGURE_FILENAMES)
    assert all(result.path.parent == tmp_path for result in results)
    assert all(result.path.exists() and result.path.stat().st_size > 100 for result in results)
    assert not (tmp_path / "outputs").exists()
    assert not (tmp_path / "article_ready").exists()


def test_figure_builders_run_with_headless_matplotlib_backend(tmp_path):
    frame = make_method_comparison_frame()

    build_required_article_figures(make_config(tmp_path), frame, tmp_path)

    assert matplotlib.get_backend().lower() == "agg"


def test_primary_result_fields_are_declared_for_figure_three_source_linkage():
    fields = primary_result_fields_for_variant(
        PRIMARY_FIGURE_VARIANT_RELATIVE_HALF_WIDTH_CONVERGENCE
    )

    assert (
        fields
        == PRIMARY_RESULT_FIELDS_BY_VARIANT[PRIMARY_FIGURE_VARIANT_RELATIVE_HALF_WIDTH_CONVERGENCE]
    )
    assert set(fields).issubset(METHOD_COMPARISON_TABLE_COLUMNS)
    assert FIGURE_ID_PRIMARY_RESULT in FIGURE_TEXT_LABELS_BY_ID
