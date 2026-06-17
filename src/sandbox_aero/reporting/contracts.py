"""Contracts for run-scoped article-ready output packages."""

from collections.abc import Iterable
from dataclasses import dataclass, field
from math import isfinite
from pathlib import Path
from typing import Final

from sandbox_aero.experiments.reference_comparison import DEFAULT_N_REF, DEFAULT_REFERENCE_SEED
from sandbox_aero.experiments.stopping_comparison import (
    DEFAULT_BATCH_SIZE,
    DEFAULT_COMPARISON_SAMPLING_METHODS,
    DEFAULT_COMPARISON_SEED,
)
from sandbox_aero.sampling.plans import (
    DEFAULT_ALTITUDE_RANGE,
    DEFAULT_SPEED_RANGE,
    SUPPORTED_SAMPLING_METHODS,
    SamplingRange,
)
from sandbox_aero.stopping.contracts import (
    DEFAULT_ASAPY_THRESHOLD,
    DEFAULT_CONFIDENCE_LEVEL,
    DEFAULT_K_CONFIRM,
    DEFAULT_N_MAX,
    DEFAULT_N_MIN,
    DEFAULT_RELATIVE_EPSILON,
)

PACKAGE_MODE_SMOKE: Final = "smoke"
PACKAGE_MODE_FULL: Final = "full"
SUPPORTED_PACKAGE_MODES: Final[frozenset[str]] = frozenset(
    {
        PACKAGE_MODE_SMOKE,
        PACKAGE_MODE_FULL,
    }
)

DEFAULT_ARTICLE_PACKAGE_OUTPUT_ROOT: Final = Path("outputs") / "article_ready"

MANIFEST_FILENAME: Final = "manifest.json"
CROSSWALK_FILENAME: Final = "crosswalk.csv"
DATA_DIRECTORY_NAME: Final = "data"
TABLES_DIRECTORY_NAME: Final = "tables"
FIGURES_DIRECTORY_NAME: Final = "figures"

REFERENCE_SUMMARY_DATA_FILENAME: Final = "reference_summary.csv"
REFERENCE_COMPARISON_DATA_FILENAME: Final = "reference_comparison.csv"
REQUIRED_DATA_FILENAMES: Final = (
    REFERENCE_SUMMARY_DATA_FILENAME,
    REFERENCE_COMPARISON_DATA_FILENAME,
)

EXPERIMENTAL_CONFIGURATION_TABLE_FILENAME: Final = "table_1_experimental_configuration.csv"
METHOD_COMPARISON_TABLE_FILENAME: Final = "table_2_method_comparison.csv"
REQUIRED_TABLE_FILENAMES: Final = (
    EXPERIMENTAL_CONFIGURATION_TABLE_FILENAME,
    METHOD_COMPARISON_TABLE_FILENAME,
)

CONCEPTUAL_SCENARIO_FIGURE_FILENAME: Final = "figure_1_conceptual_scenario.pdf"
EXPERIMENTAL_CYCLE_FIGURE_FILENAME: Final = "figure_2_experimental_cycle.pdf"
PRIMARY_RESULT_FIGURE_FILENAME: Final = "figure_3_primary_result.pdf"
REQUIRED_FIGURE_FILENAMES: Final = (
    CONCEPTUAL_SCENARIO_FIGURE_FILENAME,
    EXPERIMENTAL_CYCLE_FIGURE_FILENAME,
    PRIMARY_RESULT_FIGURE_FILENAME,
)

REQUIRED_ROOT_FILENAMES: Final = (
    MANIFEST_FILENAME,
    CROSSWALK_FILENAME,
)
REQUIRED_DATA_RELATIVE_PATHS: Final = tuple(
    Path(DATA_DIRECTORY_NAME) / filename for filename in REQUIRED_DATA_FILENAMES
)
REQUIRED_TABLE_RELATIVE_PATHS: Final = tuple(
    Path(TABLES_DIRECTORY_NAME) / filename for filename in REQUIRED_TABLE_FILENAMES
)
REQUIRED_FIGURE_RELATIVE_PATHS: Final = tuple(
    Path(FIGURES_DIRECTORY_NAME) / filename for filename in REQUIRED_FIGURE_FILENAMES
)
REQUIRED_ARTIFACT_RELATIVE_PATHS: Final = (
    *(Path(filename) for filename in REQUIRED_ROOT_FILENAMES),
    *REQUIRED_DATA_RELATIVE_PATHS,
    *REQUIRED_TABLE_RELATIVE_PATHS,
    *REQUIRED_FIGURE_RELATIVE_PATHS,
)

PRIMARY_FIGURE_VARIANT_RELATIVE_HALF_WIDTH_CONVERGENCE: Final = "relative_half_width_convergence"
PRIMARY_FIGURE_VARIANT_METHOD_COST_ERROR_COMPARISON: Final = "method_cost_error_comparison"
SUPPORTED_PRIMARY_FIGURE_VARIANTS: Final[frozenset[str]] = frozenset(
    {
        PRIMARY_FIGURE_VARIANT_RELATIVE_HALF_WIDTH_CONVERGENCE,
        PRIMARY_FIGURE_VARIANT_METHOD_COST_ERROR_COMPARISON,
    }
)

_RUN_ID_ALLOWED_CHARACTERS: Final = frozenset(
    "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-"
)


@dataclass(frozen=True)
class ArticlePackageConfig:
    """Configuration boundary for one local article-ready output package."""

    run_id: str
    package_mode: str
    output_root: Path = field(default=DEFAULT_ARTICLE_PACKAGE_OUTPUT_ROOT)
    sample_count: int = DEFAULT_N_MAX
    batch_size: int = DEFAULT_BATCH_SIZE
    campaign_seed: int = DEFAULT_COMPARISON_SEED
    reference_sample_count: int = DEFAULT_N_REF
    reference_seed: int = DEFAULT_REFERENCE_SEED
    sampling_methods: Iterable[str] = DEFAULT_COMPARISON_SAMPLING_METHODS
    confidence_level: float = DEFAULT_CONFIDENCE_LEVEL
    relative_epsilon: float = DEFAULT_RELATIVE_EPSILON
    n_min: int = DEFAULT_N_MIN
    k_confirm: int = DEFAULT_K_CONFIRM
    asapy_threshold: float = DEFAULT_ASAPY_THRESHOLD
    fixed_budget: int | None = None
    altitude_range: SamplingRange = field(default=DEFAULT_ALTITUDE_RANGE)
    speed_range: SamplingRange = field(default=DEFAULT_SPEED_RANGE)
    primary_figure_variant: str = PRIMARY_FIGURE_VARIANT_RELATIVE_HALF_WIDTH_CONVERGENCE

    def __post_init__(self) -> None:
        """Validate package metadata, sampling, stopping, and reference settings."""
        _validate_run_id(self.run_id)
        _validate_output_root(self.output_root)

        _validate_positive_integer("sample_count", self.sample_count)
        _validate_positive_integer("batch_size", self.batch_size)
        _validate_positive_integer("campaign_seed", self.campaign_seed)
        _validate_positive_integer("reference_sample_count", self.reference_sample_count)
        _validate_positive_integer("reference_seed", self.reference_seed)
        _validate_package_mode(self.package_mode, self.reference_sample_count)

        method_values = _sampling_methods_as_tuple(self.sampling_methods)
        _validate_sampling_methods(method_values)
        object.__setattr__(self, "sampling_methods", method_values)

        _validate_probability("confidence_level", self.confidence_level)
        _validate_positive_finite_number("relative_epsilon", self.relative_epsilon)
        _validate_positive_integer("n_min", self.n_min)
        _validate_positive_integer("k_confirm", self.k_confirm)
        _validate_positive_finite_number("asapy_threshold", self.asapy_threshold)
        if self.n_min > self.sample_count:
            raise ValueError("n_min must be less than or equal to sample_count")

        if self.fixed_budget is not None:
            _validate_positive_integer("fixed_budget", self.fixed_budget)
            if self.fixed_budget > self.sample_count:
                raise ValueError("fixed_budget must be less than or equal to sample_count")

        if not isinstance(self.altitude_range, SamplingRange):
            raise ValueError("altitude_range must be a SamplingRange")
        if not isinstance(self.speed_range, SamplingRange):
            raise ValueError("speed_range must be a SamplingRange")
        _validate_primary_figure_variant(self.primary_figure_variant)

    @property
    def package_dir(self) -> Path:
        """Run-scoped package directory under the configured output root."""
        return self.output_root / self.run_id

    @property
    def data_dir(self) -> Path:
        """Directory for consolidated package data files."""
        return self.package_dir / DATA_DIRECTORY_NAME

    @property
    def tables_dir(self) -> Path:
        """Directory for article table CSV files."""
        return self.package_dir / TABLES_DIRECTORY_NAME

    @property
    def figures_dir(self) -> Path:
        """Directory for article figure PDF files."""
        return self.package_dir / FIGURES_DIRECTORY_NAME

    @property
    def manifest_path(self) -> Path:
        """Expected manifest path for this package."""
        return self.package_dir / MANIFEST_FILENAME

    @property
    def crosswalk_path(self) -> Path:
        """Expected exhibit crosswalk path for this package."""
        return self.package_dir / CROSSWALK_FILENAME

    @property
    def required_data_paths(self) -> tuple[Path, ...]:
        """Expected consolidated data paths for this package."""
        return tuple(self.package_dir / path for path in REQUIRED_DATA_RELATIVE_PATHS)

    @property
    def required_table_paths(self) -> tuple[Path, ...]:
        """Expected article table paths for this package."""
        return tuple(self.package_dir / path for path in REQUIRED_TABLE_RELATIVE_PATHS)

    @property
    def required_figure_paths(self) -> tuple[Path, ...]:
        """Expected article figure paths for this package."""
        return tuple(self.package_dir / path for path in REQUIRED_FIGURE_RELATIVE_PATHS)

    @property
    def required_artifact_paths(self) -> tuple[Path, ...]:
        """All required package artifact paths in deterministic contract order."""
        return tuple(self.package_dir / path for path in REQUIRED_ARTIFACT_RELATIVE_PATHS)


@dataclass(frozen=True)
class ArticlePackageResult:
    """Path contract returned by article package builders after writing artifacts."""

    package_dir: Path
    manifest_path: Path
    crosswalk_path: Path
    data_paths: tuple[Path, ...]
    table_paths: tuple[Path, ...]
    figure_paths: tuple[Path, ...]

    def __post_init__(self) -> None:
        """Store all artifact targets as ``Path`` values without touching the filesystem."""
        object.__setattr__(self, "package_dir", Path(self.package_dir))
        object.__setattr__(self, "manifest_path", Path(self.manifest_path))
        object.__setattr__(self, "crosswalk_path", Path(self.crosswalk_path))
        object.__setattr__(self, "data_paths", _paths_as_tuple("data_paths", self.data_paths))
        object.__setattr__(self, "table_paths", _paths_as_tuple("table_paths", self.table_paths))
        object.__setattr__(self, "figure_paths", _paths_as_tuple("figure_paths", self.figure_paths))


def _validate_run_id(run_id: str) -> None:
    if not isinstance(run_id, str):
        raise ValueError("run_id must be a string")
    if not run_id or not run_id.strip():
        raise ValueError("run_id must be non-empty")
    if run_id != run_id.strip():
        raise ValueError("run_id must not contain leading or trailing whitespace")
    if run_id in {".", ".."} or ".." in run_id:
        raise ValueError("run_id must not contain path traversal segments")
    if "/" in run_id or "\\" in run_id:
        raise ValueError("run_id must not contain path separators")

    invalid_characters = sorted(set(run_id) - _RUN_ID_ALLOWED_CHARACTERS)
    if invalid_characters:
        invalid_text = "".join(invalid_characters)
        raise ValueError(
            "run_id may contain only letters, numbers, underscores, and hyphens; "
            f"invalid characters: {invalid_text!r}"
        )


def _validate_package_mode(package_mode: str, reference_sample_count: int) -> None:
    if not isinstance(package_mode, str):
        raise ValueError("package_mode must be a string")
    if package_mode not in SUPPORTED_PACKAGE_MODES:
        supported_modes = ", ".join(sorted(SUPPORTED_PACKAGE_MODES))
        raise ValueError(f"package_mode must be one of: {supported_modes}")
    if package_mode == PACKAGE_MODE_FULL and reference_sample_count < DEFAULT_N_REF:
        raise ValueError(
            "package_mode='full' requires reference_sample_count greater than or equal "
            f"to {DEFAULT_N_REF}"
        )


def _validate_output_root(output_root: Path) -> None:
    if not isinstance(output_root, Path):
        raise ValueError("output_root must be a pathlib.Path")


def _validate_sampling_methods(sampling_methods: tuple[str, ...]) -> None:
    if not sampling_methods:
        raise ValueError("sampling_methods must not be empty")
    if len(set(sampling_methods)) != len(sampling_methods):
        raise ValueError("sampling_methods must not contain duplicate values")

    unsupported_methods = [
        method for method in sampling_methods if method not in SUPPORTED_SAMPLING_METHODS
    ]
    if unsupported_methods:
        supported_methods = ", ".join(sorted(SUPPORTED_SAMPLING_METHODS))
        unsupported_text = ", ".join(str(method) for method in unsupported_methods)
        raise ValueError(
            "sampling_methods include unsupported values: "
            f"{unsupported_text}. Supported values: {supported_methods}"
        )


def _sampling_methods_as_tuple(sampling_methods: Iterable[str]) -> tuple[str, ...]:
    if isinstance(sampling_methods, str):
        return (sampling_methods,)
    try:
        return tuple(sampling_methods)
    except TypeError as exc:
        raise ValueError("sampling_methods must be an iterable of method labels") from exc


def _validate_primary_figure_variant(primary_figure_variant: str) -> None:
    if not isinstance(primary_figure_variant, str):
        raise ValueError("primary_figure_variant must be a string")
    if primary_figure_variant not in SUPPORTED_PRIMARY_FIGURE_VARIANTS:
        supported_variants = ", ".join(sorted(SUPPORTED_PRIMARY_FIGURE_VARIANTS))
        raise ValueError(f"primary_figure_variant must be one of: {supported_variants}")


def _validate_positive_integer(name: str, value: int) -> None:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} must be an integer")
    if value <= 0:
        raise ValueError(f"{name} must be positive")


def _validate_positive_finite_number(name: str, value: float) -> None:
    if isinstance(value, bool) or not isinstance(value, int | float):
        raise ValueError(f"{name} must be a number")
    if not isfinite(float(value)):
        raise ValueError(f"{name} must be finite")
    if value <= 0:
        raise ValueError(f"{name} must be positive")


def _validate_probability(name: str, value: float) -> None:
    if isinstance(value, bool) or not isinstance(value, int | float):
        raise ValueError(f"{name} must be a number")
    if not isfinite(float(value)):
        raise ValueError(f"{name} must be finite")
    if value <= 0 or value >= 1:
        raise ValueError(f"{name} must be between 0 and 1")


def _paths_as_tuple(name: str, paths: Iterable[Path]) -> tuple[Path, ...]:
    if isinstance(paths, str):
        raise ValueError(f"{name} must be an iterable of paths")
    try:
        return tuple(Path(path) for path in paths)
    except TypeError as exc:
        raise ValueError(f"{name} must be an iterable of paths") from exc


__all__ = (
    "ArticlePackageConfig",
    "ArticlePackageResult",
    "CONCEPTUAL_SCENARIO_FIGURE_FILENAME",
    "CROSSWALK_FILENAME",
    "DATA_DIRECTORY_NAME",
    "DEFAULT_ARTICLE_PACKAGE_OUTPUT_ROOT",
    "EXPERIMENTAL_CONFIGURATION_TABLE_FILENAME",
    "EXPERIMENTAL_CYCLE_FIGURE_FILENAME",
    "FIGURES_DIRECTORY_NAME",
    "MANIFEST_FILENAME",
    "METHOD_COMPARISON_TABLE_FILENAME",
    "PACKAGE_MODE_FULL",
    "PACKAGE_MODE_SMOKE",
    "PRIMARY_FIGURE_VARIANT_METHOD_COST_ERROR_COMPARISON",
    "PRIMARY_FIGURE_VARIANT_RELATIVE_HALF_WIDTH_CONVERGENCE",
    "PRIMARY_RESULT_FIGURE_FILENAME",
    "REFERENCE_COMPARISON_DATA_FILENAME",
    "REFERENCE_SUMMARY_DATA_FILENAME",
    "REQUIRED_ARTIFACT_RELATIVE_PATHS",
    "REQUIRED_DATA_FILENAMES",
    "REQUIRED_DATA_RELATIVE_PATHS",
    "REQUIRED_FIGURE_FILENAMES",
    "REQUIRED_FIGURE_RELATIVE_PATHS",
    "REQUIRED_ROOT_FILENAMES",
    "REQUIRED_TABLE_FILENAMES",
    "REQUIRED_TABLE_RELATIVE_PATHS",
    "SUPPORTED_PACKAGE_MODES",
    "SUPPORTED_PRIMARY_FIGURE_VARIANTS",
    "TABLES_DIRECTORY_NAME",
)
