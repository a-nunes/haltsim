import dataclasses
from math import inf, nan
from pathlib import Path

import pytest

from sandbox_aero.experiments.reference_comparison import DEFAULT_N_REF
from sandbox_aero.reporting.contracts import (
    CONCEPTUAL_SCENARIO_FIGURE_FILENAME,
    CROSSWALK_FILENAME,
    DATA_DIRECTORY_NAME,
    EXPERIMENTAL_CONFIGURATION_TABLE_FILENAME,
    EXPERIMENTAL_CYCLE_FIGURE_FILENAME,
    FIGURES_DIRECTORY_NAME,
    MANIFEST_FILENAME,
    METHOD_COMPARISON_TABLE_FILENAME,
    PACKAGE_MODE_FULL,
    PACKAGE_MODE_SMOKE,
    PRIMARY_FIGURE_VARIANT_METHOD_COST_ERROR_COMPARISON,
    PRIMARY_FIGURE_VARIANT_RELATIVE_HALF_WIDTH_CONVERGENCE,
    PRIMARY_RESULT_FIGURE_FILENAME,
    REFERENCE_COMPARISON_DATA_FILENAME,
    REFERENCE_SUMMARY_DATA_FILENAME,
    REQUIRED_ARTIFACT_RELATIVE_PATHS,
    REQUIRED_DATA_FILENAMES,
    REQUIRED_DATA_RELATIVE_PATHS,
    REQUIRED_FIGURE_FILENAMES,
    REQUIRED_FIGURE_RELATIVE_PATHS,
    REQUIRED_ROOT_FILENAMES,
    REQUIRED_TABLE_FILENAMES,
    REQUIRED_TABLE_RELATIVE_PATHS,
    SUPPORTED_PACKAGE_MODES,
    SUPPORTED_PRIMARY_FIGURE_VARIANTS,
    TABLES_DIRECTORY_NAME,
    ArticlePackageConfig,
    ArticlePackageResult,
)
from sandbox_aero.sampling import SamplingRange

EXPECTED_ROOT_FILENAMES = (
    "manifest.json",
    "crosswalk.csv",
)
EXPECTED_DATA_FILENAMES = (
    "reference_summary.csv",
    "reference_comparison.csv",
)
EXPECTED_TABLE_FILENAMES = (
    "table_1_experimental_configuration.csv",
    "table_2_method_comparison.csv",
)
EXPECTED_FIGURE_FILENAMES = (
    "figure_1_conceptual_scenario.pdf",
    "figure_2_experimental_cycle.pdf",
    "figure_3_primary_result.pdf",
)


def test_article_package_config_accepts_valid_smoke_config_with_reduced_counts(tmp_path):
    config = ArticlePackageConfig(
        run_id="smoke_run",
        package_mode=PACKAGE_MODE_SMOKE,
        output_root=tmp_path / "article_ready",
        sample_count=6,
        reference_sample_count=12,
        batch_size=3,
        n_min=3,
        sampling_methods=("lhs", "mc"),
    )

    assert config.package_mode == "smoke"
    assert config.sample_count == 6
    assert config.reference_sample_count == 12
    assert config.sampling_methods == ("lhs", "mc")
    assert config.package_dir == tmp_path / "article_ready" / "smoke_run"
    assert config.data_dir == config.package_dir / DATA_DIRECTORY_NAME
    assert config.tables_dir == config.package_dir / TABLES_DIRECTORY_NAME
    assert config.figures_dir == config.package_dir / FIGURES_DIRECTORY_NAME


def test_article_package_config_accepts_valid_full_config_at_default_reference_size(tmp_path):
    config = ArticlePackageConfig(
        run_id="full_run",
        package_mode=PACKAGE_MODE_FULL,
        output_root=tmp_path / "article_ready",
        reference_sample_count=DEFAULT_N_REF,
    )

    assert config.package_mode == "full"
    assert config.reference_sample_count == DEFAULT_N_REF
    assert config.package_dir == tmp_path / "article_ready" / "full_run"


def test_full_mode_rejects_reduced_reference_sample_count(tmp_path):
    with pytest.raises(ValueError, match="package_mode='full'.*reference_sample_count"):
        ArticlePackageConfig(
            run_id="full_reduced",
            package_mode=PACKAGE_MODE_FULL,
            output_root=tmp_path,
            reference_sample_count=DEFAULT_N_REF - 1,
        )


@pytest.mark.parametrize(
    "invalid_run_id, expected_message",
    [
        ("", "non-empty"),
        ("   ", "non-empty"),
        (" run", "whitespace"),
        ("run ", "whitespace"),
        ("..", "path traversal"),
        ("run..one", "path traversal"),
        ("run/one", "path separators"),
        ("run\\one", "path separators"),
    ],
)
def test_article_package_config_rejects_invalid_run_ids(
    tmp_path,
    invalid_run_id,
    expected_message,
):
    with pytest.raises(ValueError, match=expected_message):
        ArticlePackageConfig(
            run_id=invalid_run_id,
            package_mode=PACKAGE_MODE_SMOKE,
            output_root=tmp_path,
        )


def test_article_package_config_rejects_run_id_with_unsafe_characters(tmp_path):
    with pytest.raises(ValueError, match="run_id.*letters"):
        ArticlePackageConfig(
            run_id="run one",
            package_mode=PACKAGE_MODE_SMOKE,
            output_root=tmp_path,
        )


def test_article_package_config_rejects_invalid_package_mode(tmp_path):
    with pytest.raises(ValueError, match="package_mode.*full.*smoke"):
        ArticlePackageConfig(
            run_id="bad_mode",
            package_mode="development",
            output_root=tmp_path,
        )


def test_article_package_config_rejects_non_path_output_root():
    with pytest.raises(ValueError, match="output_root"):
        ArticlePackageConfig(
            run_id="bad_output_root",
            package_mode=PACKAGE_MODE_SMOKE,
            output_root="outputs/article_ready",
        )


@pytest.mark.parametrize(
    "field_name",
    [
        "sample_count",
        "batch_size",
        "campaign_seed",
        "reference_sample_count",
        "reference_seed",
        "n_min",
        "k_confirm",
        "fixed_budget",
    ],
)
@pytest.mark.parametrize("invalid_value", [True, 1.5, "1"])
def test_integer_fields_reject_booleans_floats_and_strings(
    tmp_path,
    field_name,
    invalid_value,
):
    kwargs = {field_name: invalid_value}

    with pytest.raises(ValueError, match=field_name):
        ArticlePackageConfig(
            run_id="bad_integer",
            package_mode=PACKAGE_MODE_SMOKE,
            output_root=tmp_path,
            **kwargs,
        )


@pytest.mark.parametrize(
    "field_name",
    [
        "sample_count",
        "batch_size",
        "campaign_seed",
        "reference_sample_count",
        "reference_seed",
        "n_min",
        "k_confirm",
        "fixed_budget",
    ],
)
@pytest.mark.parametrize("invalid_value", [0, -1])
def test_integer_fields_reject_zero_and_negative_values(tmp_path, field_name, invalid_value):
    kwargs = {field_name: invalid_value}

    with pytest.raises(ValueError, match=field_name):
        ArticlePackageConfig(
            run_id="bad_count",
            package_mode=PACKAGE_MODE_SMOKE,
            output_root=tmp_path,
            **kwargs,
        )


def test_n_min_and_fixed_budget_must_not_exceed_sample_count(tmp_path):
    with pytest.raises(ValueError, match="n_min.*sample_count"):
        ArticlePackageConfig(
            run_id="bad_n_min",
            package_mode=PACKAGE_MODE_SMOKE,
            output_root=tmp_path,
            sample_count=10,
            n_min=11,
        )

    with pytest.raises(ValueError, match="fixed_budget.*sample_count"):
        ArticlePackageConfig(
            run_id="bad_fixed_budget",
            package_mode=PACKAGE_MODE_SMOKE,
            output_root=tmp_path,
            sample_count=10,
            n_min=10,
            fixed_budget=11,
        )


@pytest.mark.parametrize("invalid_value", [0, 1, -0.1, 1.1, inf, -inf, nan, True, "0.95"])
def test_confidence_level_rejects_invalid_values(tmp_path, invalid_value):
    with pytest.raises(ValueError, match="confidence_level"):
        ArticlePackageConfig(
            run_id="bad_confidence",
            package_mode=PACKAGE_MODE_SMOKE,
            output_root=tmp_path,
            confidence_level=invalid_value,
        )


@pytest.mark.parametrize("field_name", ["relative_epsilon", "asapy_threshold"])
@pytest.mark.parametrize("invalid_value", [0, -0.01, inf, -inf, nan, True, "0.02"])
def test_thresholds_reject_non_positive_non_finite_and_non_numeric_values(
    tmp_path,
    field_name,
    invalid_value,
):
    kwargs = {field_name: invalid_value}

    with pytest.raises(ValueError, match=field_name):
        ArticlePackageConfig(
            run_id="bad_threshold",
            package_mode=PACKAGE_MODE_SMOKE,
            output_root=tmp_path,
            **kwargs,
        )


def test_relative_epsilon_and_asapy_threshold_are_distinct_validated_fields(tmp_path):
    config = ArticlePackageConfig(
        run_id="thresholds",
        package_mode=PACKAGE_MODE_SMOKE,
        output_root=tmp_path,
        relative_epsilon=0.03,
        asapy_threshold=0.01,
    )

    assert config.relative_epsilon == 0.03
    assert config.asapy_threshold == 0.01

    with pytest.raises(ValueError, match="relative_epsilon"):
        ArticlePackageConfig(
            run_id="bad_fwci",
            package_mode=PACKAGE_MODE_SMOKE,
            output_root=tmp_path,
            relative_epsilon=-0.03,
            asapy_threshold=0.01,
        )
    with pytest.raises(ValueError, match="asapy_threshold"):
        ArticlePackageConfig(
            run_id="bad_asapy",
            package_mode=PACKAGE_MODE_SMOKE,
            output_root=tmp_path,
            relative_epsilon=0.03,
            asapy_threshold=-0.01,
        )


@pytest.mark.parametrize(
    "sampling_methods",
    [
        (),
        ("lhs", "lhs"),
        ("unsupported",),
        object(),
    ],
)
def test_article_package_config_rejects_invalid_sampling_methods(tmp_path, sampling_methods):
    with pytest.raises(ValueError, match="sampling_methods"):
        ArticlePackageConfig(
            run_id="bad_sampling",
            package_mode=PACKAGE_MODE_SMOKE,
            output_root=tmp_path,
            sampling_methods=sampling_methods,
        )


@pytest.mark.parametrize("field_name", ["altitude_range", "speed_range"])
def test_article_package_config_rejects_non_sampling_ranges(tmp_path, field_name):
    kwargs = {field_name: (1.0, 2.0)}

    with pytest.raises(ValueError, match=field_name):
        ArticlePackageConfig(
            run_id="bad_range",
            package_mode=PACKAGE_MODE_SMOKE,
            output_root=tmp_path,
            **kwargs,
        )


def test_sampling_range_rejects_invalid_bounds_before_config_use():
    with pytest.raises(ValueError, match="upper"):
        SamplingRange(lower=10.0, upper=10.0)


def test_article_package_config_rejects_invalid_primary_figure_variant(tmp_path):
    with pytest.raises(ValueError, match="primary_figure_variant"):
        ArticlePackageConfig(
            run_id="bad_variant",
            package_mode=PACKAGE_MODE_SMOKE,
            output_root=tmp_path,
            primary_figure_variant="unknown_variant",
        )


def test_article_package_config_is_immutable(tmp_path):
    config = ArticlePackageConfig(
        run_id="immutable",
        package_mode=PACKAGE_MODE_SMOKE,
        output_root=tmp_path,
    )

    with pytest.raises(dataclasses.FrozenInstanceError):
        config.run_id = "changed"


def test_package_layout_constants_define_exact_required_artifacts():
    assert SUPPORTED_PACKAGE_MODES == frozenset({"smoke", "full"})
    assert PACKAGE_MODE_SMOKE == "smoke"
    assert PACKAGE_MODE_FULL == "full"
    assert MANIFEST_FILENAME == "manifest.json"
    assert CROSSWALK_FILENAME == "crosswalk.csv"
    assert REQUIRED_ROOT_FILENAMES == EXPECTED_ROOT_FILENAMES
    assert REQUIRED_DATA_FILENAMES == EXPECTED_DATA_FILENAMES
    assert REQUIRED_TABLE_FILENAMES == EXPECTED_TABLE_FILENAMES
    assert REQUIRED_FIGURE_FILENAMES == EXPECTED_FIGURE_FILENAMES
    assert REFERENCE_SUMMARY_DATA_FILENAME == "reference_summary.csv"
    assert REFERENCE_COMPARISON_DATA_FILENAME == "reference_comparison.csv"
    assert EXPERIMENTAL_CONFIGURATION_TABLE_FILENAME == "table_1_experimental_configuration.csv"
    assert METHOD_COMPARISON_TABLE_FILENAME == "table_2_method_comparison.csv"
    assert CONCEPTUAL_SCENARIO_FIGURE_FILENAME == "figure_1_conceptual_scenario.pdf"
    assert EXPERIMENTAL_CYCLE_FIGURE_FILENAME == "figure_2_experimental_cycle.pdf"
    assert PRIMARY_RESULT_FIGURE_FILENAME == "figure_3_primary_result.pdf"
    assert len(REQUIRED_DATA_FILENAMES) == 2
    assert len(REQUIRED_TABLE_FILENAMES) == 2
    assert len(REQUIRED_FIGURE_FILENAMES) == 3


def test_required_artifact_relative_paths_are_deterministic():
    assert REQUIRED_DATA_RELATIVE_PATHS == tuple(
        Path(DATA_DIRECTORY_NAME) / filename for filename in EXPECTED_DATA_FILENAMES
    )
    assert REQUIRED_TABLE_RELATIVE_PATHS == tuple(
        Path(TABLES_DIRECTORY_NAME) / filename for filename in EXPECTED_TABLE_FILENAMES
    )
    assert REQUIRED_FIGURE_RELATIVE_PATHS == tuple(
        Path(FIGURES_DIRECTORY_NAME) / filename for filename in EXPECTED_FIGURE_FILENAMES
    )
    assert REQUIRED_ARTIFACT_RELATIVE_PATHS == (
        Path("manifest.json"),
        Path("crosswalk.csv"),
        Path("data/reference_summary.csv"),
        Path("data/reference_comparison.csv"),
        Path("tables/table_1_experimental_configuration.csv"),
        Path("tables/table_2_method_comparison.csv"),
        Path("figures/figure_1_conceptual_scenario.pdf"),
        Path("figures/figure_2_experimental_cycle.pdf"),
        Path("figures/figure_3_primary_result.pdf"),
    )


def test_primary_figure_variant_constants_are_stable():
    assert PRIMARY_FIGURE_VARIANT_RELATIVE_HALF_WIDTH_CONVERGENCE == (
        "relative_half_width_convergence"
    )
    assert PRIMARY_FIGURE_VARIANT_METHOD_COST_ERROR_COMPARISON == "method_cost_error_comparison"
    assert SUPPORTED_PRIMARY_FIGURE_VARIANTS == frozenset(
        {
            "relative_half_width_convergence",
            "method_cost_error_comparison",
        }
    )


def test_article_package_config_builds_expected_artifact_paths(tmp_path):
    config = ArticlePackageConfig(
        run_id="path_contract",
        package_mode=PACKAGE_MODE_SMOKE,
        output_root=tmp_path / "article_ready",
    )
    package_dir = tmp_path / "article_ready" / "path_contract"

    assert config.manifest_path == package_dir / "manifest.json"
    assert config.crosswalk_path == package_dir / "crosswalk.csv"
    assert config.required_data_paths == tuple(
        package_dir / relative_path for relative_path in REQUIRED_DATA_RELATIVE_PATHS
    )
    assert config.required_table_paths == tuple(
        package_dir / relative_path for relative_path in REQUIRED_TABLE_RELATIVE_PATHS
    )
    assert config.required_figure_paths == tuple(
        package_dir / relative_path for relative_path in REQUIRED_FIGURE_RELATIVE_PATHS
    )
    assert config.required_artifact_paths == tuple(
        package_dir / relative_path for relative_path in REQUIRED_ARTIFACT_RELATIVE_PATHS
    )


def test_article_package_result_stores_paths_without_writing_files(tmp_path):
    package_dir = tmp_path / "package"
    result = ArticlePackageResult(
        package_dir=package_dir,
        manifest_path=package_dir / MANIFEST_FILENAME,
        crosswalk_path=package_dir / CROSSWALK_FILENAME,
        data_paths=[package_dir / "data" / REFERENCE_SUMMARY_DATA_FILENAME],
        table_paths=[package_dir / "tables" / EXPERIMENTAL_CONFIGURATION_TABLE_FILENAME],
        figure_paths=[package_dir / "figures" / CONCEPTUAL_SCENARIO_FIGURE_FILENAME],
    )

    assert isinstance(result.package_dir, Path)
    assert isinstance(result.manifest_path, Path)
    assert isinstance(result.crosswalk_path, Path)
    assert all(isinstance(path, Path) for path in result.data_paths)
    assert all(isinstance(path, Path) for path in result.table_paths)
    assert all(isinstance(path, Path) for path in result.figure_paths)
    assert result.data_paths == (package_dir / "data" / REFERENCE_SUMMARY_DATA_FILENAME,)
    assert result.table_paths == (
        package_dir / "tables" / EXPERIMENTAL_CONFIGURATION_TABLE_FILENAME,
    )
    assert result.figure_paths == (package_dir / "figures" / CONCEPTUAL_SCENARIO_FIGURE_FILENAME,)
    assert not package_dir.exists()


def test_article_package_result_is_immutable(tmp_path):
    package_dir = tmp_path / "package"
    result = ArticlePackageResult(
        package_dir=package_dir,
        manifest_path=package_dir / MANIFEST_FILENAME,
        crosswalk_path=package_dir / CROSSWALK_FILENAME,
        data_paths=(),
        table_paths=(),
        figure_paths=(),
    )

    with pytest.raises(dataclasses.FrozenInstanceError):
        result.package_dir = tmp_path / "other"
