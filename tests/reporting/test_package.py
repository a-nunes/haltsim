import json
from pathlib import Path

import pandas as pd
import pytest

from sandbox_aero.experiments.reference_comparison import (
    REFERENCE_COMPARISON_COLUMNS,
    REFERENCE_SUMMARY_COLUMNS,
)
from sandbox_aero.reporting.contracts import (
    MANIFEST_FILENAME,
    PACKAGE_MODE_SMOKE,
    REQUIRED_ARTIFACT_RELATIVE_PATHS,
    REQUIRED_DATA_RELATIVE_PATHS,
    REQUIRED_FIGURE_RELATIVE_PATHS,
    REQUIRED_TABLE_RELATIVE_PATHS,
    ArticlePackageConfig,
)
from sandbox_aero.reporting.crosswalk import CROSSWALK_COLUMNS, REQUIRED_EXHIBIT_IDS
from sandbox_aero.reporting.package import build_article_package
from sandbox_aero.reporting.tables import (
    EXPERIMENTAL_CONFIGURATION_TABLE_COLUMNS,
    METHOD_COMPARISON_TABLE_COLUMNS,
)


def make_smoke_config(tmp_path: Path, *, run_id: str = "test_smoke") -> ArticlePackageConfig:
    return ArticlePackageConfig(
        run_id=run_id,
        package_mode=PACKAGE_MODE_SMOKE,
        output_root=tmp_path / "article_ready",
        sample_count=6,
        batch_size=3,
        reference_sample_count=12,
        campaign_seed=2027,
        reference_seed=3027,
        n_min=3,
        relative_epsilon=0.03,
        asapy_threshold=0.01,
        fixed_budget=6,
    )


def read_manifest(path: Path) -> dict[str, object]:
    return json.loads(path.read_text(encoding="utf-8"))


def assert_relative_to(path: Path, parent: Path) -> None:
    path.resolve().relative_to(parent.resolve())


def test_build_article_package_writes_complete_smoke_package_under_run_directory(tmp_path):
    config = make_smoke_config(tmp_path)

    result = build_article_package(config)

    assert result.package_dir == tmp_path / "article_ready" / "test_smoke"
    assert_relative_to(result.package_dir, config.output_root)
    assert result.manifest_path == result.package_dir / "manifest.json"
    assert result.crosswalk_path == result.package_dir / "crosswalk.csv"
    assert result.data_paths == tuple(
        result.package_dir / relative_path for relative_path in REQUIRED_DATA_RELATIVE_PATHS
    )
    assert result.table_paths == tuple(
        result.package_dir / relative_path for relative_path in REQUIRED_TABLE_RELATIVE_PATHS
    )
    assert result.figure_paths == tuple(
        result.package_dir / relative_path for relative_path in REQUIRED_FIGURE_RELATIVE_PATHS
    )

    produced_files = [path for path in result.package_dir.rglob("*") if path.is_file()]
    assert sorted(path.relative_to(result.package_dir) for path in produced_files) == sorted(
        REQUIRED_ARTIFACT_RELATIVE_PATHS
    )
    assert all(path.exists() for path in produced_files)
    assert all(path.stat().st_size > 100 for path in result.figure_paths)


def test_build_article_package_rejects_existing_non_empty_package_directory(tmp_path):
    config = make_smoke_config(tmp_path, run_id="already_exists")
    config.package_dir.mkdir(parents=True)
    sentinel = config.package_dir / "previous_package_file.txt"
    sentinel.write_text("previous output", encoding="utf-8")

    with pytest.raises(ValueError, match="already exists and is not empty"):
        build_article_package(config)

    assert sentinel.read_text(encoding="utf-8") == "previous output"
    assert not config.data_dir.exists()
    assert not config.tables_dir.exists()
    assert not config.figures_dir.exists()


def test_build_article_package_writes_reference_data_with_stable_schemas(tmp_path):
    result = build_article_package(make_smoke_config(tmp_path))
    reference_summary = pd.read_csv(result.data_paths[0])
    reference_comparison = pd.read_csv(result.data_paths[1])

    assert list(reference_summary.columns) == list(REFERENCE_SUMMARY_COLUMNS)
    assert list(reference_comparison.columns) == list(REFERENCE_COMPARISON_COLUMNS)
    assert set(reference_summary["reference_mode"]) == {PACKAGE_MODE_SMOKE}
    assert set(reference_comparison["reference_mode"]) == {PACKAGE_MODE_SMOKE}
    assert set(reference_comparison["final_state"]).issuperset({"n_max_reached"})
    assert "reference_absolute_error" in reference_comparison.columns
    assert "best_region_distance" in reference_comparison.columns


def test_build_article_package_writes_article_tables_with_stable_schemas(tmp_path):
    result = build_article_package(make_smoke_config(tmp_path))
    table_1 = pd.read_csv(result.table_paths[0])
    table_2 = pd.read_csv(result.table_paths[1])

    assert list(table_1.columns) == list(EXPERIMENTAL_CONFIGURATION_TABLE_COLUMNS)
    assert list(table_2.columns) == list(METHOD_COMPARISON_TABLE_COLUMNS)
    assert "safe_scenario_language" in set(table_1["item"])
    assert "n_max_reached" in set(table_2["stop_reason"])
    assert "reference_absolute_error" in table_2.columns
    assert "best_region_distance" in table_2.columns


def test_build_article_package_writes_manifest_and_crosswalk_metadata(tmp_path):
    config = make_smoke_config(tmp_path)
    result = build_article_package(config)
    manifest = read_manifest(result.manifest_path)
    crosswalk = pd.read_csv(result.crosswalk_path)

    assert result.manifest_path.name == MANIFEST_FILENAME
    assert manifest["run_id"] == config.run_id
    assert manifest["package_mode"] == PACKAGE_MODE_SMOKE
    assert manifest["reference_mode"] == PACKAGE_MODE_SMOKE
    assert manifest["missing_artifacts"] == []
    assert manifest["primary_figure_variant"] == config.primary_figure_variant
    assert manifest["produced_files"] == [
        relative_path.as_posix() for relative_path in REQUIRED_ARTIFACT_RELATIVE_PATHS
    ]
    assert any("n_max_reached" in caveat for caveat in manifest["methodology_caveats"])

    assert list(crosswalk.columns) == list(CROSSWALK_COLUMNS)
    assert crosswalk["exhibit_id"].to_list() == list(REQUIRED_EXHIBIT_IDS)
    assert len(crosswalk) == 5
    assert set(crosswalk["package_mode"]) == {PACKAGE_MODE_SMOKE}
    assert "figures/figure_3_primary_result.pdf" in set(crosswalk["output_file"])
    figure_3_caveat = crosswalk.loc[crosswalk["exhibit_id"] == "figure_3", "caveat"].iloc[0]
    assert config.primary_figure_variant in figure_3_caveat


def test_build_article_package_creates_no_files_outside_configured_package_dir(
    tmp_path,
    monkeypatch,
):
    monkeypatch.chdir(tmp_path)
    config = make_smoke_config(tmp_path)

    result = build_article_package(config)

    assert sorted(path.name for path in tmp_path.iterdir()) == ["article_ready"]
    all_files = [path for path in tmp_path.rglob("*") if path.is_file()]
    assert all_files
    for path in all_files:
        assert_relative_to(path, result.package_dir)
    assert not (tmp_path / "outputs").exists()


def test_build_article_package_returned_paths_are_existing_files_inside_package(tmp_path):
    result = build_article_package(make_smoke_config(tmp_path))
    artifact_paths = (
        result.manifest_path,
        result.crosswalk_path,
        *result.data_paths,
        *result.table_paths,
        *result.figure_paths,
    )

    assert result.package_dir.is_dir()
    assert len(artifact_paths) == len(REQUIRED_ARTIFACT_RELATIVE_PATHS)
    for path in artifact_paths:
        assert path.is_file()
        assert_relative_to(path, result.package_dir)

    assert tuple(path.relative_to(result.package_dir) for path in artifact_paths) == (
        Path("manifest.json"),
        Path("crosswalk.csv"),
        *REQUIRED_DATA_RELATIVE_PATHS,
        *REQUIRED_TABLE_RELATIVE_PATHS,
        *REQUIRED_FIGURE_RELATIVE_PATHS,
    )
