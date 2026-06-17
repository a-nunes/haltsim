"""Pure package manifest builder for article-ready reporting outputs."""

from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import Final

import pandas as pd

from sandbox_aero import __version__
from sandbox_aero.config import PROJECT_NAME
from sandbox_aero.experiments.stopping_comparison import (
    DEFAULT_COMPARISON_STOPPING_METHODS,
    DEFAULT_EVALUATION_MODES,
)
from sandbox_aero.reporting.contracts import (
    REQUIRED_ARTIFACT_RELATIVE_PATHS,
    ArticlePackageConfig,
)
from sandbox_aero.reporting.crosswalk import (
    DEFAULT_ARTIFACT_RELATIVE_PATHS_BY_KEY,
    EXHIBIT_TITLES,
    REQUIRED_EXHIBIT_IDS,
)
from sandbox_aero.reporting.tables import (
    EXPERIMENTAL_CONFIGURATION_TABLE_COLUMNS,
    METHOD_COMPARISON_TABLE_COLUMNS,
)
from sandbox_aero.sampling.plans import SamplingRange
from sandbox_aero.scenarios.route_scenario import (
    DEFAULT_ROUTE_DISTANCE_NM,
    DEFAULT_SCENARIO_LABEL,
)
from sandbox_aero.stopping.contracts import STOPPING_METHOD_ROLES

SCENARIO_KIND: Final = "simplified synthetic stochastic route bench"
PRIMARY_METRIC: Final = "fuel_consumed"
AUXILIARY_METRIC: Final = (
    "relative_half_width; reference_error; minimum_fuel_error; best_region_distance"
)
SEED_POLICY: Final = (
    "Campaign seed is shared across configured sampling methods; empirical reference seed "
    "uses deterministic method offsets where the reference builder applies them."
)

MANIFEST_FIELDS: Final = (
    "run_id",
    "package_mode",
    "created_by",
    "scenario_label",
    "scenario_kind",
    "route_distance_nm",
    "altitude_range_ft",
    "speed_range_kt",
    "sampling_methods",
    "stopping_methods",
    "evaluation_modes",
    "reference_mode",
    "reference_sample_count",
    "campaign_seed",
    "reference_seed",
    "seed_policy",
    "confidence_level",
    "relative_epsilon",
    "asapy_threshold",
    "batch_size",
    "n_min",
    "n_max",
    "k_confirm",
    "fixed_budget",
    "primary_metric",
    "auxiliary_metric",
    "primary_figure_variant",
    "produced_files",
    "required_exhibits",
    "missing_artifacts",
    "methodology_caveats",
)

DEFAULT_METHODOLOGY_CAVEATS: Final = (
    "Sandbox Aero v1 is a simplified synthetic stochastic route/economic-navigation bench, "
    "not a high-fidelity aeronautical simulator.",
    "Fuel consumption is a plausible diagnostic metric for method comparison, not the "
    "scientific contribution itself.",
    "Sequential FWCI diagnostics are reported empirically; nominal coverage is not claimed.",
    "relative_epsilon is the FWCI relative half-width threshold; asapy_threshold is the "
    "AsaPy-inspired relative-change threshold and is not semantically equivalent.",
)


def build_package_manifest(
    config: ArticlePackageConfig,
    *,
    artifact_paths: Mapping[str, Path | str] | None = None,
    table_1: pd.DataFrame | None = None,
    table_2: pd.DataFrame | None = None,
    reference_summary: pd.DataFrame | None = None,
    reference_comparison: pd.DataFrame | None = None,
    caveats: Iterable[str] = (),
) -> dict[str, object]:
    """Build JSON-serializable package metadata without touching the filesystem."""
    if not isinstance(config, ArticlePackageConfig):
        raise ValueError("config must be an ArticlePackageConfig")

    _validate_optional_frame(
        table_1,
        frame_name="table_1",
        required_columns=EXPERIMENTAL_CONFIGURATION_TABLE_COLUMNS,
    )
    _validate_optional_frame(
        table_2,
        frame_name="table_2",
        required_columns=METHOD_COMPARISON_TABLE_COLUMNS,
    )
    _validate_optional_frame(reference_summary, frame_name="reference_summary")
    _validate_optional_frame(reference_comparison, frame_name="reference_comparison")

    represented_paths = _represented_artifact_paths(
        artifact_paths or DEFAULT_ARTIFACT_RELATIVE_PATHS_BY_KEY,
        config=config,
    )
    manifest = {
        "run_id": config.run_id,
        "package_mode": config.package_mode,
        "created_by": f"{PROJECT_NAME} {__version__}",
        "scenario_label": DEFAULT_SCENARIO_LABEL,
        "scenario_kind": SCENARIO_KIND,
        "route_distance_nm": DEFAULT_ROUTE_DISTANCE_NM,
        "altitude_range_ft": _range_metadata(config.altitude_range, unit="ft"),
        "speed_range_kt": _range_metadata(config.speed_range, unit="kt"),
        "sampling_methods": list(config.sampling_methods),
        "stopping_methods": _stopping_method_metadata(),
        "evaluation_modes": list(DEFAULT_EVALUATION_MODES),
        "reference_mode": config.package_mode,
        "reference_sample_count": config.reference_sample_count,
        "campaign_seed": config.campaign_seed,
        "reference_seed": config.reference_seed,
        "seed_policy": SEED_POLICY,
        "confidence_level": config.confidence_level,
        "relative_epsilon": config.relative_epsilon,
        "asapy_threshold": config.asapy_threshold,
        "batch_size": config.batch_size,
        "n_min": config.n_min,
        "n_max": config.sample_count,
        "k_confirm": config.k_confirm,
        "fixed_budget": config.fixed_budget,
        "primary_metric": PRIMARY_METRIC,
        "auxiliary_metric": AUXILIARY_METRIC,
        "primary_figure_variant": config.primary_figure_variant,
        "produced_files": _produced_files(represented_paths),
        "required_exhibits": _required_exhibits(represented_paths),
        "missing_artifacts": _missing_artifacts(represented_paths),
        "methodology_caveats": _methodology_caveats(config.package_mode, caveats),
    }
    return {field: manifest[field] for field in MANIFEST_FIELDS}


def _validate_optional_frame(
    frame: pd.DataFrame | None,
    *,
    frame_name: str,
    required_columns: tuple[str, ...] = (),
) -> None:
    if frame is None:
        return
    if not isinstance(frame, pd.DataFrame):
        raise ValueError(f"{frame_name} must be a pandas DataFrame when provided")
    if frame.empty:
        raise ValueError(f"{frame_name} must not be empty when provided")

    missing_columns = [column for column in required_columns if column not in frame.columns]
    if missing_columns:
        missing_text = ", ".join(missing_columns)
        raise ValueError(f"{frame_name} missing required columns: {missing_text}")


def _represented_artifact_paths(
    artifact_paths: Mapping[str, Path | str],
    *,
    config: ArticlePackageConfig,
) -> frozenset[str]:
    if not isinstance(artifact_paths, Mapping):
        raise ValueError("artifact_paths must be a mapping of artifact keys to paths")
    return frozenset(
        _relative_artifact_path(path, config=config) for path in artifact_paths.values()
    )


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


def _produced_files(represented_paths: frozenset[str]) -> list[str]:
    required_paths = _required_artifact_strings()
    extras = sorted(represented_paths - set(required_paths))
    return [path for path in required_paths if path in represented_paths] + extras


def _missing_artifacts(represented_paths: frozenset[str]) -> list[str]:
    return [path for path in _required_artifact_strings() if path not in represented_paths]


def _required_artifact_strings() -> tuple[str, ...]:
    return tuple(path.as_posix() for path in REQUIRED_ARTIFACT_RELATIVE_PATHS)


def _required_exhibits(represented_paths: frozenset[str]) -> list[dict[str, str | bool]]:
    return [
        {
            "exhibit_id": exhibit_id,
            "exhibit_title": EXHIBIT_TITLES[exhibit_id],
            "output_file": _exhibit_output_file(exhibit_id),
            "represented": _exhibit_output_file(exhibit_id) in represented_paths,
        }
        for exhibit_id in REQUIRED_EXHIBIT_IDS
    ]


def _exhibit_output_file(exhibit_id: str) -> str:
    path_by_exhibit = {
        REQUIRED_EXHIBIT_IDS[0]: REQUIRED_ARTIFACT_RELATIVE_PATHS[4],
        REQUIRED_EXHIBIT_IDS[1]: REQUIRED_ARTIFACT_RELATIVE_PATHS[5],
        REQUIRED_EXHIBIT_IDS[2]: REQUIRED_ARTIFACT_RELATIVE_PATHS[6],
        REQUIRED_EXHIBIT_IDS[3]: REQUIRED_ARTIFACT_RELATIVE_PATHS[7],
        REQUIRED_EXHIBIT_IDS[4]: REQUIRED_ARTIFACT_RELATIVE_PATHS[8],
    }
    return path_by_exhibit[exhibit_id].as_posix()


def _range_metadata(sampling_range: SamplingRange, *, unit: str) -> dict[str, float | str]:
    return {
        "lower": float(sampling_range.lower),
        "upper": float(sampling_range.upper),
        "unit": unit,
    }


def _stopping_method_metadata() -> list[dict[str, str]]:
    return [
        {
            "method": method,
            "role": STOPPING_METHOD_ROLES[method],
        }
        for method in DEFAULT_COMPARISON_STOPPING_METHODS
    ]


def _methodology_caveats(package_mode: str, caveats: Iterable[str]) -> list[str]:
    mode_caveat = (
        "Smoke package mode marks development/demo evidence and must not be treated as "
        "full SIGE 2026 article evidence."
        if package_mode == "smoke"
        else "Full package mode marks article-candidate evidence that still requires human review."
    )
    return [*DEFAULT_METHODOLOGY_CAVEATS, mode_caveat, *tuple(caveats)]


__all__ = (
    "AUXILIARY_METRIC",
    "DEFAULT_METHODOLOGY_CAVEATS",
    "MANIFEST_FIELDS",
    "PRIMARY_METRIC",
    "SCENARIO_KIND",
    "SEED_POLICY",
    "build_package_manifest",
)
