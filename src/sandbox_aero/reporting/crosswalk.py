"""Pure exhibit crosswalk builder for article-ready reporting packages."""

from collections.abc import Iterable, Mapping
from pathlib import Path
from types import MappingProxyType
from typing import Final

import pandas as pd

from sandbox_aero.experiments.stopping_comparison import DEFAULT_COMPARISON_STOPPING_METHODS
from sandbox_aero.reporting.contracts import (
    CROSSWALK_FILENAME,
    MANIFEST_FILENAME,
    REQUIRED_DATA_RELATIVE_PATHS,
    REQUIRED_FIGURE_RELATIVE_PATHS,
    REQUIRED_TABLE_RELATIVE_PATHS,
    ArticlePackageConfig,
)
from sandbox_aero.reporting.tables import (
    METHOD_COMPARISON_TABLE_COLUMNS,
)

EXHIBIT_ID_TABLE_1: Final = "table_1"
EXHIBIT_ID_TABLE_2: Final = "table_2"
EXHIBIT_ID_FIGURE_1: Final = "figure_1"
EXHIBIT_ID_FIGURE_2: Final = "figure_2"
EXHIBIT_ID_FIGURE_3: Final = "figure_3"
REQUIRED_EXHIBIT_IDS: Final = (
    EXHIBIT_ID_TABLE_1,
    EXHIBIT_ID_TABLE_2,
    EXHIBIT_ID_FIGURE_1,
    EXHIBIT_ID_FIGURE_2,
    EXHIBIT_ID_FIGURE_3,
)

EXHIBIT_TITLES: Final[Mapping[str, str]] = MappingProxyType(
    {
        EXHIBIT_ID_TABLE_1: "Table 1: Experimental configuration",
        EXHIBIT_ID_TABLE_2: "Table 2: Method comparison",
        EXHIBIT_ID_FIGURE_1: "Figure 1: Conceptual scenario view",
        EXHIBIT_ID_FIGURE_2: "Figure 2: Sandbox experimental cycle",
        EXHIBIT_ID_FIGURE_3: "Figure 3: Primary result figure",
    }
)

ARTIFACT_KEY_MANIFEST: Final = "manifest"
ARTIFACT_KEY_CROSSWALK: Final = "crosswalk"
ARTIFACT_KEY_REFERENCE_SUMMARY: Final = "reference_summary"
ARTIFACT_KEY_REFERENCE_COMPARISON: Final = "reference_comparison"
ARTIFACT_KEY_TABLE_1: Final = EXHIBIT_ID_TABLE_1
ARTIFACT_KEY_TABLE_2: Final = EXHIBIT_ID_TABLE_2
ARTIFACT_KEY_FIGURE_1: Final = EXHIBIT_ID_FIGURE_1
ARTIFACT_KEY_FIGURE_2: Final = EXHIBIT_ID_FIGURE_2
ARTIFACT_KEY_FIGURE_3: Final = EXHIBIT_ID_FIGURE_3

DEFAULT_ARTIFACT_RELATIVE_PATHS_BY_KEY: Final[Mapping[str, Path]] = MappingProxyType(
    {
        ARTIFACT_KEY_MANIFEST: Path(MANIFEST_FILENAME),
        ARTIFACT_KEY_CROSSWALK: Path(CROSSWALK_FILENAME),
        ARTIFACT_KEY_REFERENCE_SUMMARY: REQUIRED_DATA_RELATIVE_PATHS[0],
        ARTIFACT_KEY_REFERENCE_COMPARISON: REQUIRED_DATA_RELATIVE_PATHS[1],
        ARTIFACT_KEY_TABLE_1: REQUIRED_TABLE_RELATIVE_PATHS[0],
        ARTIFACT_KEY_TABLE_2: REQUIRED_TABLE_RELATIVE_PATHS[1],
        ARTIFACT_KEY_FIGURE_1: REQUIRED_FIGURE_RELATIVE_PATHS[0],
        ARTIFACT_KEY_FIGURE_2: REQUIRED_FIGURE_RELATIVE_PATHS[1],
        ARTIFACT_KEY_FIGURE_3: REQUIRED_FIGURE_RELATIVE_PATHS[2],
    }
)
REQUIRED_CROSSWALK_ARTIFACT_KEYS: Final = (
    ARTIFACT_KEY_REFERENCE_SUMMARY,
    ARTIFACT_KEY_REFERENCE_COMPARISON,
    ARTIFACT_KEY_TABLE_1,
    ARTIFACT_KEY_TABLE_2,
    ARTIFACT_KEY_FIGURE_1,
    ARTIFACT_KEY_FIGURE_2,
    ARTIFACT_KEY_FIGURE_3,
)

CROSSWALK_COLUMNS: Final = (
    "exhibit_id",
    "exhibit_title",
    "output_file",
    "source_data_files",
    "run_id",
    "package_mode",
    "sampling_methods",
    "stopping_methods",
    "fields_used",
    "caveat",
)

_NOT_APPLICABLE: Final = "not_applicable"


CROSSWALK_CAVEATS_BY_EXHIBIT: Final[Mapping[str, str]] = MappingProxyType(
    {
        EXHIBIT_ID_TABLE_1: (
            "Configuration table describes a simplified synthetic stochastic route bench; "
            "it is not aircraft-certification evidence."
        ),
        EXHIBIT_ID_TABLE_2: (
            "Method comparison preserves stop reasons including n_max_reached and should not "
            "be read as a composite ranking."
        ),
        EXHIBIT_ID_FIGURE_1: (
            "Conceptual scenario view uses conservative labels and does not imply a "
            "high-fidelity aeronautical simulator."
        ),
        EXHIBIT_ID_FIGURE_2: (
            "Experimental-cycle figure summarizes the campaign-level workflow and should not "
            "be interpreted as a fixed altitude-speed grid."
        ),
        EXHIBIT_ID_FIGURE_3: (
            "Primary result figure is diagnostic for this local sandbox package; sequential "
            "FWCI coverage is not claimed as nominal."
        ),
    }
)


def build_default_artifact_path_map() -> dict[str, Path]:
    """Return the required package artifact paths in semantic-key order."""
    return dict(DEFAULT_ARTIFACT_RELATIVE_PATHS_BY_KEY)


def build_exhibit_crosswalk(
    config: ArticlePackageConfig,
    *,
    artifact_paths: Mapping[str, Path | str] | None = None,
    caveats: Iterable[str] = (),
) -> pd.DataFrame:
    """Build the exhibit-level provenance crosswalk without touching the filesystem."""
    if not isinstance(config, ArticlePackageConfig):
        raise ValueError("config must be an ArticlePackageConfig")

    resolved_paths = _validated_artifact_paths(
        artifact_paths or DEFAULT_ARTIFACT_RELATIVE_PATHS_BY_KEY,
        config=config,
    )
    common_caveat_suffix = _format_common_caveats(config.package_mode, caveats)
    rows = [
        _build_crosswalk_row(
            config,
            exhibit_id=EXHIBIT_ID_TABLE_1,
            output_key=ARTIFACT_KEY_TABLE_1,
            source_keys=(ARTIFACT_KEY_REFERENCE_SUMMARY,),
            sampling_methods=config.sampling_methods,
            stopping_methods=DEFAULT_COMPARISON_STOPPING_METHODS,
            fields_used=(
                "scenario_label",
                "scenario_kind",
                "route_distance_nm",
                "altitude_range_ft",
                "speed_range_kt",
                "sampling_methods",
                "stopping_methods",
                "relative_epsilon",
                "asapy_threshold",
            ),
            artifact_paths=resolved_paths,
            caveat_suffix=common_caveat_suffix,
        ),
        _build_crosswalk_row(
            config,
            exhibit_id=EXHIBIT_ID_TABLE_2,
            output_key=ARTIFACT_KEY_TABLE_2,
            source_keys=(ARTIFACT_KEY_REFERENCE_COMPARISON,),
            sampling_methods=config.sampling_methods,
            stopping_methods=DEFAULT_COMPARISON_STOPPING_METHODS,
            fields_used=METHOD_COMPARISON_TABLE_COLUMNS,
            artifact_paths=resolved_paths,
            caveat_suffix=common_caveat_suffix,
        ),
        _build_crosswalk_row(
            config,
            exhibit_id=EXHIBIT_ID_FIGURE_1,
            output_key=ARTIFACT_KEY_FIGURE_1,
            source_keys=(ARTIFACT_KEY_REFERENCE_SUMMARY,),
            sampling_methods=config.sampling_methods,
            stopping_methods=(_NOT_APPLICABLE,),
            fields_used=(
                "scenario_label",
                "route_distance_nm",
                "altitude_range_ft",
                "speed_range_kt",
                "uncertainty_sources",
            ),
            artifact_paths=resolved_paths,
            caveat_suffix=common_caveat_suffix,
        ),
        _build_crosswalk_row(
            config,
            exhibit_id=EXHIBIT_ID_FIGURE_2,
            output_key=ARTIFACT_KEY_FIGURE_2,
            source_keys=(ARTIFACT_KEY_REFERENCE_SUMMARY, ARTIFACT_KEY_REFERENCE_COMPARISON),
            sampling_methods=config.sampling_methods,
            stopping_methods=DEFAULT_COMPARISON_STOPPING_METHODS,
            fields_used=(
                "sampling_methods",
                "stopping_methods",
                "evaluation_modes",
                "reference_mode",
                "required_exhibits",
            ),
            artifact_paths=resolved_paths,
            caveat_suffix=common_caveat_suffix,
        ),
        _build_crosswalk_row(
            config,
            exhibit_id=EXHIBIT_ID_FIGURE_3,
            output_key=ARTIFACT_KEY_FIGURE_3,
            source_keys=(ARTIFACT_KEY_REFERENCE_COMPARISON,),
            sampling_methods=config.sampling_methods,
            stopping_methods=DEFAULT_COMPARISON_STOPPING_METHODS,
            fields_used=_primary_result_fields(config.primary_figure_variant),
            artifact_paths=resolved_paths,
            caveat_suffix=(
                f"Primary result variant: {config.primary_figure_variant}. {common_caveat_suffix}"
            ),
        ),
    ]
    return pd.DataFrame(rows, columns=CROSSWALK_COLUMNS)


def _build_crosswalk_row(
    config: ArticlePackageConfig,
    *,
    exhibit_id: str,
    output_key: str,
    source_keys: tuple[str, ...],
    sampling_methods: Iterable[str],
    stopping_methods: Iterable[str],
    fields_used: Iterable[str],
    artifact_paths: Mapping[str, str],
    caveat_suffix: str,
) -> dict[str, str]:
    caveat = f"{CROSSWALK_CAVEATS_BY_EXHIBIT[exhibit_id]} {caveat_suffix}".strip()
    return {
        "exhibit_id": exhibit_id,
        "exhibit_title": EXHIBIT_TITLES[exhibit_id],
        "output_file": artifact_paths[output_key],
        "source_data_files": _join_values(artifact_paths[key] for key in source_keys),
        "run_id": config.run_id,
        "package_mode": config.package_mode,
        "sampling_methods": _join_values(sampling_methods),
        "stopping_methods": _join_values(stopping_methods),
        "fields_used": _join_values(fields_used),
        "caveat": caveat,
    }


def _validated_artifact_paths(
    artifact_paths: Mapping[str, Path | str],
    *,
    config: ArticlePackageConfig,
) -> dict[str, str]:
    if not isinstance(artifact_paths, Mapping):
        raise ValueError("artifact_paths must be a mapping of artifact keys to paths")

    missing_keys = [key for key in REQUIRED_CROSSWALK_ARTIFACT_KEYS if key not in artifact_paths]
    if missing_keys:
        missing_text = ", ".join(missing_keys)
        raise ValueError(f"artifact_paths missing required keys: {missing_text}")

    return {
        key: _relative_artifact_path(path, config=config) for key, path in artifact_paths.items()
    }


def _relative_artifact_path(path_value: Path | str, *, config: ArticlePackageConfig) -> str:
    path = Path(path_value)
    if path.is_absolute():
        try:
            path = path.relative_to(config.package_dir)
        except ValueError as exc:
            raise ValueError(
                "artifact_paths must be relative paths or absolute paths inside package_dir"
            ) from exc
    if path == Path(".") or ".." in path.parts:
        raise ValueError("artifact_paths must not contain empty or parent-directory paths")
    return path.as_posix()


def _primary_result_fields(primary_figure_variant: str) -> tuple[str, ...]:
    if primary_figure_variant == "method_cost_error_comparison":
        return (
            "primary_figure_variant",
            "sampling_method",
            "stopping_method",
            "samples_used",
            "cost_reduction",
            "reference_absolute_error",
            "best_region_distance",
            "stop_reason",
            "final_state",
        )
    return (
        "primary_figure_variant",
        "sampling_method",
        "stopping_method",
        "samples_used",
        "relative_half_width",
        "reference_absolute_error",
        "stop_reason",
        "final_state",
    )


def _format_common_caveats(package_mode: str, caveats: Iterable[str]) -> str:
    values = [_package_mode_caveat(package_mode), *tuple(caveats)]
    return _join_values(value for value in values if value)


def _package_mode_caveat(package_mode: str) -> str:
    if package_mode == "smoke":
        return "Package mode smoke marks development/demo evidence, not article-candidate evidence."
    return "Package mode full marks article-candidate evidence subject to human review."


def _join_values(values: Iterable[object]) -> str:
    return "; ".join(str(value) for value in values)


__all__ = (
    "ARTIFACT_KEY_CROSSWALK",
    "ARTIFACT_KEY_FIGURE_1",
    "ARTIFACT_KEY_FIGURE_2",
    "ARTIFACT_KEY_FIGURE_3",
    "ARTIFACT_KEY_MANIFEST",
    "ARTIFACT_KEY_REFERENCE_COMPARISON",
    "ARTIFACT_KEY_REFERENCE_SUMMARY",
    "ARTIFACT_KEY_TABLE_1",
    "ARTIFACT_KEY_TABLE_2",
    "CROSSWALK_CAVEATS_BY_EXHIBIT",
    "CROSSWALK_COLUMNS",
    "DEFAULT_ARTIFACT_RELATIVE_PATHS_BY_KEY",
    "EXHIBIT_ID_FIGURE_1",
    "EXHIBIT_ID_FIGURE_2",
    "EXHIBIT_ID_FIGURE_3",
    "EXHIBIT_ID_TABLE_1",
    "EXHIBIT_ID_TABLE_2",
    "EXHIBIT_TITLES",
    "REQUIRED_CROSSWALK_ARTIFACT_KEYS",
    "REQUIRED_EXHIBIT_IDS",
    "build_default_artifact_path_map",
    "build_exhibit_crosswalk",
)
