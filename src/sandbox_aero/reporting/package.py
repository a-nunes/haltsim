"""Filesystem writer for complete article-ready reporting packages."""

import json
from collections.abc import Mapping
from pathlib import Path
from typing import Final

import pandas as pd

from sandbox_aero.experiments.reference_comparison import (
    ReferenceComparisonConfig,
    ReferenceComparisonResult,
    build_reference_comparison,
)
from sandbox_aero.reporting.contracts import (
    ArticlePackageConfig,
    ArticlePackageResult,
)
from sandbox_aero.reporting.crosswalk import (
    ARTIFACT_KEY_CROSSWALK,
    ARTIFACT_KEY_FIGURE_1,
    ARTIFACT_KEY_FIGURE_2,
    ARTIFACT_KEY_FIGURE_3,
    ARTIFACT_KEY_MANIFEST,
    ARTIFACT_KEY_REFERENCE_COMPARISON,
    ARTIFACT_KEY_REFERENCE_SUMMARY,
    ARTIFACT_KEY_TABLE_1,
    ARTIFACT_KEY_TABLE_2,
    build_exhibit_crosswalk,
)
from sandbox_aero.reporting.figures import build_required_article_figures
from sandbox_aero.reporting.manifest import build_package_manifest
from sandbox_aero.reporting.tables import (
    build_experimental_configuration_table,
    build_method_comparison_table,
)

_PACKAGE_WRITER_CAVEATS: Final = (
    "Package writer produced all required artifacts locally under the run-scoped "
    "package directory.",
    "Table 2 and Figure 3 retain stop reasons such as n_max_reached and "
    "empirical reference metrics.",
)


def build_article_package(config: ArticlePackageConfig) -> ArticlePackageResult:
    """Build a complete local article-ready output package from one configuration."""
    if not isinstance(config, ArticlePackageConfig):
        raise ValueError("config must be an ArticlePackageConfig")

    _prepare_package_directories(config)

    reference_result = build_reference_comparison(_reference_config_from_article_config(config))
    data_paths = _write_reference_data(config, reference_result)

    table_1 = build_experimental_configuration_table(config)
    table_2 = build_method_comparison_table(reference_result.reference_comparison)
    table_paths = _write_article_tables(config, table_1=table_1, table_2=table_2)

    figure_results = build_required_article_figures(config, table_2, config.figures_dir)
    figure_paths = tuple(result.path for result in figure_results)

    artifact_paths = _artifact_paths_by_key(
        config,
        data_paths=data_paths,
        table_paths=table_paths,
        figure_paths=figure_paths,
    )
    manifest = build_package_manifest(
        config,
        artifact_paths=artifact_paths,
        table_1=table_1,
        table_2=table_2,
        reference_summary=reference_result.reference_summary,
        reference_comparison=reference_result.reference_comparison,
        caveats=_PACKAGE_WRITER_CAVEATS,
    )
    crosswalk = build_exhibit_crosswalk(
        config,
        artifact_paths=artifact_paths,
        caveats=_PACKAGE_WRITER_CAVEATS,
    )
    _write_manifest(config.manifest_path, manifest)
    _write_frame(crosswalk, config.crosswalk_path)

    result = ArticlePackageResult(
        package_dir=config.package_dir,
        manifest_path=config.manifest_path,
        crosswalk_path=config.crosswalk_path,
        data_paths=data_paths,
        table_paths=table_paths,
        figure_paths=figure_paths,
    )
    _validate_result_paths(result, output_root=config.output_root)
    return result


def _reference_config_from_article_config(
    config: ArticlePackageConfig,
) -> ReferenceComparisonConfig:
    return ReferenceComparisonConfig(
        sample_count=config.sample_count,
        batch_size=config.batch_size,
        campaign_seed=config.campaign_seed,
        reference_sample_count=config.reference_sample_count,
        reference_seed=config.reference_seed,
        reference_mode=config.package_mode,
        sampling_methods=config.sampling_methods,
        confidence_level=config.confidence_level,
        relative_epsilon=config.relative_epsilon,
        n_min=config.n_min,
        k_confirm=config.k_confirm,
        asapy_threshold=config.asapy_threshold,
        fixed_budget=config.fixed_budget,
        altitude_range=config.altitude_range,
        speed_range=config.speed_range,
    )


def _prepare_package_directories(config: ArticlePackageConfig) -> None:
    package_dir = config.package_dir
    _ensure_path_inside(package_dir, config.output_root, description="package_dir")
    if package_dir.exists() and not package_dir.is_dir():
        raise ValueError(
            "article package path already exists and is not a directory: "
            f"{package_dir}"
        )
    if package_dir.exists() and any(package_dir.iterdir()):
        raise ValueError(
            "article package directory already exists and is not empty: "
            f"{package_dir}. Choose a new run_id or output_root."
        )

    try:
        config.data_dir.mkdir(parents=True, exist_ok=True)
        config.tables_dir.mkdir(parents=True, exist_ok=True)
        config.figures_dir.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        raise ValueError(
            f"could not create article package directories under {package_dir}"
        ) from exc

    for directory in (config.data_dir, config.tables_dir, config.figures_dir):
        _ensure_path_inside(directory, package_dir, description="package subdirectory")


def _write_reference_data(
    config: ArticlePackageConfig,
    reference_result: ReferenceComparisonResult,
) -> tuple[Path, ...]:
    reference_summary_path, reference_comparison_path = config.required_data_paths
    _write_frame(reference_result.reference_summary, reference_summary_path)
    _write_frame(reference_result.reference_comparison, reference_comparison_path)
    return (reference_summary_path, reference_comparison_path)


def _write_article_tables(
    config: ArticlePackageConfig,
    *,
    table_1: pd.DataFrame,
    table_2: pd.DataFrame,
) -> tuple[Path, ...]:
    table_1_path, table_2_path = config.required_table_paths
    _write_frame(table_1, table_1_path)
    _write_frame(table_2, table_2_path)
    return (table_1_path, table_2_path)


def _artifact_paths_by_key(
    config: ArticlePackageConfig,
    *,
    data_paths: tuple[Path, ...],
    table_paths: tuple[Path, ...],
    figure_paths: tuple[Path, ...],
) -> dict[str, Path]:
    expected_lengths = {
        "data_paths": (data_paths, 2),
        "table_paths": (table_paths, 2),
        "figure_paths": (figure_paths, 3),
    }
    for name, (paths, expected_length) in expected_lengths.items():
        if len(paths) != expected_length:
            raise ValueError(f"{name} must contain {expected_length} paths")

    return {
        ARTIFACT_KEY_MANIFEST: config.manifest_path,
        ARTIFACT_KEY_CROSSWALK: config.crosswalk_path,
        ARTIFACT_KEY_REFERENCE_SUMMARY: data_paths[0],
        ARTIFACT_KEY_REFERENCE_COMPARISON: data_paths[1],
        ARTIFACT_KEY_TABLE_1: table_paths[0],
        ARTIFACT_KEY_TABLE_2: table_paths[1],
        ARTIFACT_KEY_FIGURE_1: figure_paths[0],
        ARTIFACT_KEY_FIGURE_2: figure_paths[1],
        ARTIFACT_KEY_FIGURE_3: figure_paths[2],
    }


def _write_frame(frame: pd.DataFrame, path: Path) -> None:
    if not isinstance(frame, pd.DataFrame):
        raise ValueError("frame must be a pandas DataFrame")
    if frame.empty:
        raise ValueError(f"cannot write empty DataFrame to {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(path, index=False)


def _write_manifest(path: Path, manifest: Mapping[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(manifest, handle, indent=2)
        handle.write("\n")


def _validate_result_paths(result: ArticlePackageResult, *, output_root: Path) -> None:
    if not result.package_dir.exists() or not result.package_dir.is_dir():
        raise ValueError(f"article package directory was not created: {result.package_dir}")
    _ensure_path_inside(result.package_dir, output_root, description="package_dir")

    artifact_paths = (
        result.manifest_path,
        result.crosswalk_path,
        *result.data_paths,
        *result.table_paths,
        *result.figure_paths,
    )
    for path in artifact_paths:
        _ensure_existing_file_inside(path, result.package_dir)


def _ensure_existing_file_inside(path: Path, package_dir: Path) -> None:
    _ensure_path_inside(path, package_dir, description="artifact path")
    if not path.exists() or not path.is_file():
        raise ValueError(f"expected package artifact was not written: {path}")


def _ensure_path_inside(path: Path, parent: Path, *, description: str) -> None:
    try:
        path.resolve().relative_to(parent.resolve())
    except ValueError as exc:
        raise ValueError(f"{description} must be inside {parent}: {path}") from exc


__all__ = ("build_article_package",)
