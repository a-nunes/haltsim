from pathlib import Path

import pytest

from sandbox_aero.reporting.contracts import (
    PACKAGE_MODE_FULL,
    PACKAGE_MODE_SMOKE,
    ArticlePackageConfig,
)
from sandbox_aero.reporting.crosswalk import (
    ARTIFACT_KEY_FIGURE_3,
    ARTIFACT_KEY_REFERENCE_COMPARISON,
    ARTIFACT_KEY_TABLE_1,
    CROSSWALK_COLUMNS,
    EXHIBIT_ID_FIGURE_3,
    REQUIRED_EXHIBIT_IDS,
    build_default_artifact_path_map,
    build_exhibit_crosswalk,
)


def make_config(tmp_path, *, package_mode=PACKAGE_MODE_SMOKE):
    return ArticlePackageConfig(
        run_id="crosswalk_run",
        package_mode=package_mode,
        output_root=tmp_path / "article_ready",
        sample_count=8,
        batch_size=4,
        reference_sample_count=16 if package_mode == PACKAGE_MODE_SMOKE else 5_000,
        n_min=4,
        relative_epsilon=0.03,
        asapy_threshold=0.01,
        primary_figure_variant="method_cost_error_comparison",
    )


def test_crosswalk_returns_five_required_exhibits_with_stable_schema(tmp_path):
    crosswalk = build_exhibit_crosswalk(make_config(tmp_path))

    assert list(crosswalk.columns) == list(CROSSWALK_COLUMNS)
    assert crosswalk["exhibit_id"].to_list() == list(REQUIRED_EXHIBIT_IDS)
    assert len(crosswalk) == 5
    assert set(crosswalk["exhibit_id"]) == {
        "table_1",
        "table_2",
        "figure_1",
        "figure_2",
        "figure_3",
    }


def test_crosswalk_rows_include_paths_sources_methods_fields_and_caveats(tmp_path):
    config = make_config(tmp_path)
    crosswalk = build_exhibit_crosswalk(config)
    table_1 = crosswalk.loc[crosswalk["exhibit_id"] == "table_1"].iloc[0].to_dict()
    table_2 = crosswalk.loc[crosswalk["exhibit_id"] == "table_2"].iloc[0].to_dict()
    figure_3 = crosswalk.loc[crosswalk["exhibit_id"] == EXHIBIT_ID_FIGURE_3].iloc[0].to_dict()

    assert table_1["output_file"] == "tables/table_1_experimental_configuration.csv"
    assert table_1["source_data_files"] == "data/reference_summary.csv"
    assert table_1["run_id"] == config.run_id
    assert table_1["package_mode"] == PACKAGE_MODE_SMOKE
    assert table_1["sampling_methods"] == "lhs; mc"
    assert "confirmed_fwci" in table_1["stopping_methods"]
    assert "relative_epsilon" in table_1["fields_used"]
    assert "asapy_threshold" in table_1["fields_used"]
    assert "simplified synthetic" in table_1["caveat"]
    assert "smoke" in table_1["caveat"]

    assert table_2["source_data_files"] == "data/reference_comparison.csv"
    assert "n_max_reached" in table_2["caveat"]
    assert "reference_absolute_error" in table_2["fields_used"]
    assert "best_region_distance" in table_2["fields_used"]

    assert figure_3["output_file"] == "figures/figure_3_primary_result.pdf"
    assert "primary_figure_variant" in figure_3["fields_used"]
    assert "method_cost_error_comparison" in figure_3["caveat"]
    assert "nominal" in figure_3["caveat"]


def test_crosswalk_labels_full_and_smoke_without_changing_exhibit_semantics(tmp_path):
    smoke = build_exhibit_crosswalk(make_config(tmp_path, package_mode=PACKAGE_MODE_SMOKE))
    full = build_exhibit_crosswalk(make_config(tmp_path, package_mode=PACKAGE_MODE_FULL))

    assert smoke["package_mode"].to_list() == [PACKAGE_MODE_SMOKE] * 5
    assert full["package_mode"].to_list() == [PACKAGE_MODE_FULL] * 5
    assert smoke["exhibit_id"].to_list() == full["exhibit_id"].to_list()
    assert smoke["exhibit_title"].to_list() == full["exhibit_title"].to_list()
    assert "development/demo" in smoke.loc[0, "caveat"]
    assert "article-candidate" in full.loc[0, "caveat"]


def test_crosswalk_accepts_absolute_paths_inside_package_dir(tmp_path):
    config = make_config(tmp_path)
    paths = build_default_artifact_path_map()
    paths[ARTIFACT_KEY_TABLE_1] = config.package_dir / paths[ARTIFACT_KEY_TABLE_1]

    crosswalk = build_exhibit_crosswalk(config, artifact_paths=paths)

    assert crosswalk.loc[0, "output_file"] == "tables/table_1_experimental_configuration.csv"


def test_crosswalk_rejects_missing_required_table_figure_or_source_path_context(tmp_path):
    config = make_config(tmp_path)
    paths = build_default_artifact_path_map()
    paths.pop(ARTIFACT_KEY_TABLE_1)

    with pytest.raises(ValueError, match="artifact_paths.*table_1"):
        build_exhibit_crosswalk(config, artifact_paths=paths)

    paths = build_default_artifact_path_map()
    paths.pop(ARTIFACT_KEY_FIGURE_3)
    with pytest.raises(ValueError, match="artifact_paths.*figure_3"):
        build_exhibit_crosswalk(config, artifact_paths=paths)

    paths = build_default_artifact_path_map()
    paths.pop(ARTIFACT_KEY_REFERENCE_COMPARISON)
    with pytest.raises(ValueError, match="artifact_paths.*reference_comparison"):
        build_exhibit_crosswalk(config, artifact_paths=paths)


def test_crosswalk_rejects_invalid_path_context(tmp_path):
    config = make_config(tmp_path)
    paths = build_default_artifact_path_map()
    paths[ARTIFACT_KEY_TABLE_1] = Path("../outside.csv")

    with pytest.raises(ValueError, match="parent-directory"):
        build_exhibit_crosswalk(config, artifact_paths=paths)

    paths = build_default_artifact_path_map()
    paths[ARTIFACT_KEY_TABLE_1] = tmp_path / "outside.csv"
    with pytest.raises(ValueError, match="inside package_dir"):
        build_exhibit_crosswalk(config, artifact_paths=paths)


def test_crosswalk_is_side_effect_free_under_tmp_path(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    before_entries = set(tmp_path.iterdir())

    crosswalk = build_exhibit_crosswalk(make_config(tmp_path))

    assert len(crosswalk) == 5
    assert set(tmp_path.iterdir()) == before_entries == set()
    assert not (tmp_path / "manifest.json").exists()
    assert not (tmp_path / "crosswalk.csv").exists()
    assert not (tmp_path / "outputs").exists()
