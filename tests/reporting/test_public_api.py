import importlib
import sys

import sandbox_aero.experiments.reference_comparison as reference_comparison
import sandbox_aero.experiments.stopping_comparison as stopping_comparison
import sandbox_aero.reporting.contracts as contracts
import sandbox_aero.reporting.crosswalk as crosswalk
import sandbox_aero.reporting.figures as figures
import sandbox_aero.reporting.manifest as manifest
import sandbox_aero.reporting.package as package
import sandbox_aero.reporting.tables as tables
from sandbox_aero.reporting import ArticlePackageConfig, ArticlePackageResult

EXPECTED_PUBLIC_API = (
    "ARTIFACT_KEY_CROSSWALK",
    "ARTIFACT_KEY_FIGURE_1",
    "ARTIFACT_KEY_FIGURE_2",
    "ARTIFACT_KEY_FIGURE_3",
    "ARTIFACT_KEY_MANIFEST",
    "ARTIFACT_KEY_REFERENCE_COMPARISON",
    "ARTIFACT_KEY_REFERENCE_SUMMARY",
    "ARTIFACT_KEY_TABLE_1",
    "ARTIFACT_KEY_TABLE_2",
    "ArticlePackageConfig",
    "ArticlePackageResult",
    "CONCEPTUAL_SCENARIO_FIGURE_FILENAME",
    "CROSSWALK_COLUMNS",
    "CROSSWALK_FILENAME",
    "DATA_DIRECTORY_NAME",
    "DEFAULT_ARTICLE_PACKAGE_OUTPUT_ROOT",
    "DEFAULT_METHODOLOGY_CAVEATS",
    "EXHIBIT_ID_FIGURE_1",
    "EXHIBIT_ID_FIGURE_2",
    "EXHIBIT_ID_FIGURE_3",
    "EXHIBIT_ID_TABLE_1",
    "EXHIBIT_ID_TABLE_2",
    "EXPERIMENTAL_CONFIGURATION_TABLE_COLUMNS",
    "EXPERIMENTAL_CONFIGURATION_TABLE_FILENAME",
    "EXPERIMENTAL_CYCLE_FIGURE_FILENAME",
    "FIGURES_DIRECTORY_NAME",
    "FIGURE_ID_CONCEPTUAL_SCENARIO",
    "FIGURE_ID_EXPERIMENTAL_CYCLE",
    "FIGURE_ID_PRIMARY_RESULT",
    "FIGURE_TEXT_LABELS_BY_ID",
    "FigureBuildResult",
    "MANIFEST_FIELDS",
    "MANIFEST_FILENAME",
    "METHOD_COMPARISON_TABLE_COLUMNS",
    "METHOD_COMPARISON_TABLE_FILENAME",
    "PACKAGE_MODE_FULL",
    "PACKAGE_MODE_SMOKE",
    "PRIMARY_FIGURE_VARIANT_METHOD_COST_ERROR_COMPARISON",
    "PRIMARY_FIGURE_VARIANT_RELATIVE_HALF_WIDTH_CONVERGENCE",
    "PRIMARY_RESULT_FIELDS_BY_VARIANT",
    "PRIMARY_RESULT_FIGURE_FILENAME",
    "REFERENCE_COMPARISON_DATA_FILENAME",
    "REFERENCE_SUMMARY_DATA_FILENAME",
    "REQUIRED_ARTIFACT_RELATIVE_PATHS",
    "REQUIRED_DATA_FILENAMES",
    "REQUIRED_DATA_RELATIVE_PATHS",
    "REQUIRED_EXHIBIT_IDS",
    "REQUIRED_FIGURE_FILENAMES",
    "REQUIRED_FIGURE_RELATIVE_PATHS",
    "REQUIRED_ROOT_FILENAMES",
    "REQUIRED_TABLE_FILENAMES",
    "REQUIRED_TABLE_RELATIVE_PATHS",
    "SUPPORTED_PACKAGE_MODES",
    "SUPPORTED_PRIMARY_FIGURE_VARIANTS",
    "TABLES_DIRECTORY_NAME",
    "build_article_package",
    "build_conceptual_scenario_figure",
    "build_default_artifact_path_map",
    "build_exhibit_crosswalk",
    "build_experimental_configuration_table",
    "build_experimental_cycle_figure",
    "build_method_comparison_table",
    "build_package_manifest",
    "build_primary_result_figure",
    "build_required_article_figures",
    "primary_result_fields_for_variant",
)
PRIVATE_HELPERS = (
    "_validate_run_id",
    "_validate_package_mode",
    "_validate_output_root",
    "_validate_sampling_methods",
    "_sampling_methods_as_tuple",
    "_validate_primary_figure_variant",
    "_validate_positive_integer",
    "_validate_positive_finite_number",
    "_validate_probability",
    "_paths_as_tuple",
)


def test_reporting_public_imports_succeed():
    assert ArticlePackageConfig is contracts.ArticlePackageConfig
    assert ArticlePackageResult is contracts.ArticlePackageResult


def test_reporting_all_exposes_only_stable_contracts_and_constants():
    reporting_package = importlib.import_module("sandbox_aero.reporting")

    assert reporting_package.__all__ == EXPECTED_PUBLIC_API
    assert all(not symbol.startswith("_") for symbol in reporting_package.__all__)
    for symbol in PRIVATE_HELPERS:
        assert symbol not in reporting_package.__all__


def test_reexported_symbols_match_defining_modules():
    reporting_package = importlib.import_module("sandbox_aero.reporting")
    defining_modules = {
        "ARTIFACT_KEY_CROSSWALK": crosswalk,
        "ARTIFACT_KEY_FIGURE_1": crosswalk,
        "ARTIFACT_KEY_FIGURE_2": crosswalk,
        "ARTIFACT_KEY_FIGURE_3": crosswalk,
        "ARTIFACT_KEY_MANIFEST": crosswalk,
        "ARTIFACT_KEY_REFERENCE_COMPARISON": crosswalk,
        "ARTIFACT_KEY_REFERENCE_SUMMARY": crosswalk,
        "ARTIFACT_KEY_TABLE_1": crosswalk,
        "ARTIFACT_KEY_TABLE_2": crosswalk,
        "CROSSWALK_COLUMNS": crosswalk,
        "DEFAULT_METHODOLOGY_CAVEATS": manifest,
        "EXHIBIT_ID_FIGURE_1": crosswalk,
        "EXHIBIT_ID_FIGURE_2": crosswalk,
        "EXHIBIT_ID_FIGURE_3": crosswalk,
        "EXHIBIT_ID_TABLE_1": crosswalk,
        "EXHIBIT_ID_TABLE_2": crosswalk,
        "EXPERIMENTAL_CONFIGURATION_TABLE_COLUMNS": tables,
        "FIGURE_ID_CONCEPTUAL_SCENARIO": figures,
        "FIGURE_ID_EXPERIMENTAL_CYCLE": figures,
        "FIGURE_ID_PRIMARY_RESULT": figures,
        "FIGURE_TEXT_LABELS_BY_ID": figures,
        "FigureBuildResult": figures,
        "MANIFEST_FIELDS": manifest,
        "METHOD_COMPARISON_TABLE_COLUMNS": tables,
        "PRIMARY_RESULT_FIELDS_BY_VARIANT": figures,
        "REQUIRED_EXHIBIT_IDS": crosswalk,
        "build_conceptual_scenario_figure": figures,
        "build_default_artifact_path_map": crosswalk,
        "build_exhibit_crosswalk": crosswalk,
        "build_experimental_configuration_table": tables,
        "build_experimental_cycle_figure": figures,
        "build_method_comparison_table": tables,
        "build_article_package": package,
        "build_package_manifest": manifest,
        "build_primary_result_figure": figures,
        "build_required_article_figures": figures,
        "primary_result_fields_for_variant": figures,
    }

    for symbol in EXPECTED_PUBLIC_API:
        defining_module = defining_modules.get(symbol, contracts)
        assert getattr(reporting_package, symbol) is getattr(defining_module, symbol)


def test_importing_reporting_package_is_side_effect_free(capsys, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    calls = []

    def fail_if_reference_comparison_runs(*_args, **_kwargs):
        calls.append("reference_comparison")
        raise AssertionError("public import must not build reference comparisons")

    def fail_if_stopping_comparison_runs(*_args, **_kwargs):
        calls.append("stopping_comparison")
        raise AssertionError("public import must not build stopping comparisons")

    monkeypatch.setattr(
        reference_comparison,
        "build_reference_comparison",
        fail_if_reference_comparison_runs,
    )
    monkeypatch.setattr(
        stopping_comparison,
        "build_stopping_comparison",
        fail_if_stopping_comparison_runs,
    )
    sys.modules.pop("sandbox_aero.reporting", None)
    sys.modules.pop("sandbox_aero.cli", None)

    reporting_package = importlib.import_module("sandbox_aero.reporting")
    captured = capsys.readouterr()

    assert reporting_package.__all__ == EXPECTED_PUBLIC_API
    assert "sandbox_aero.cli" not in sys.modules
    assert calls == []
    assert captured.out == ""
    assert captured.err == ""
    assert list(tmp_path.iterdir()) == []


def test_matplotlib_imports_with_non_interactive_backend():
    import matplotlib

    matplotlib.use("Agg", force=True)

    assert matplotlib.get_backend().lower() == "agg"
