"""Pure article table builders for reporting outputs."""

from typing import Final

import pandas as pd

from sandbox_aero.experiments.reference_comparison import REFERENCE_COMPARISON_COLUMNS
from sandbox_aero.experiments.stopping_comparison import DEFAULT_COMPARISON_STOPPING_METHODS
from sandbox_aero.reporting.contracts import ArticlePackageConfig
from sandbox_aero.sampling.plans import SamplingRange
from sandbox_aero.scenarios.route_scenario import (
    DEFAULT_ROUTE_DISTANCE_NM,
    DEFAULT_SCENARIO_LABEL,
)
from sandbox_aero.stopping.contracts import STOPPING_METHOD_ROLES

EXPERIMENTAL_CONFIGURATION_TABLE_COLUMNS: Final = (
    "section",
    "item",
    "value",
    "notes",
)
METHOD_COMPARISON_TABLE_COLUMNS: Final = (
    "sampling_method",
    "stopping_method",
    "method_role",
    "samples_used",
    "batches_used",
    "cost_reduction",
    "relative_half_width",
    "reference_error",
    "reference_absolute_error",
    "minimum_fuel_error",
    "best_region_distance",
    "stop_reason",
    "final_state",
    "reference_mode",
    "n_ref",
)


def build_experimental_configuration_table(config: ArticlePackageConfig) -> pd.DataFrame:
    """Build Table 1 from configured reporting and existing domain defaults."""
    if not isinstance(config, ArticlePackageConfig):
        raise ValueError("config must be an ArticlePackageConfig")

    rows = [
        _table_row(
            "scenario",
            "scenario_label",
            DEFAULT_SCENARIO_LABEL,
            "Simplified synthetic route/economic-navigation bench.",
        ),
        _table_row(
            "scenario",
            "scenario_kind",
            "simplified synthetic stochastic route bench",
            "Designed for campaign-method comparison, not operational certification evidence.",
        ),
        _table_row(
            "scenario",
            "route_distance_nm",
            DEFAULT_ROUTE_DISTANCE_NM,
            "Fixed route distance in nautical miles.",
        ),
        _table_row(
            "sampling_space",
            "altitude_range_ft",
            _format_range(config.altitude_range, unit="ft"),
            "Altitude bounds shared by campaign and empirical reference sampling.",
        ),
        _table_row(
            "sampling_space",
            "speed_range_kt",
            _format_range(config.speed_range, unit="kt"),
            "Speed bounds shared by campaign and empirical reference sampling.",
        ),
        _table_row(
            "scenario",
            "uncertainty_sources",
            "route-aligned synthetic wind; residual multiplicative noise",
            "Stochastic context for repeated sampled executions.",
        ),
        _table_row(
            "metrics",
            "primary_metric",
            "fuel_consumed",
            "Synthetic fuel-consumption diagnostic used for comparisons.",
        ),
        _table_row(
            "metrics",
            "auxiliary_metrics",
            "relative_half_width; reference_error; minimum_fuel_error; best_region_distance",
            "Precision, reference, and best-region diagnostics retained for review.",
        ),
        _table_row(
            "methods",
            "sampling_methods",
            "; ".join(config.sampling_methods),
            "Configured sampling methods are reported without ranking.",
        ),
        _table_row(
            "methods",
            "stopping_methods",
            _format_stopping_methods(),
            "Roles come from stopping contracts and are reported without a composite score.",
        ),
        _table_row(
            "reference",
            "empirical_reference_mode",
            config.package_mode,
            "Local package mode label for the empirical reference evidence.",
        ),
        _table_row(
            "reference",
            "empirical_reference_sample_count",
            config.reference_sample_count,
            "High-sampling empirical approximation count, reported as n_ref.",
        ),
        _table_row(
            "stopping",
            "confidence_level",
            config.confidence_level,
            "Confidence level used by FWCI diagnostics.",
        ),
        _table_row(
            "stopping",
            "relative_epsilon",
            config.relative_epsilon,
            "FWCI relative half-width threshold; distinct from asapy_threshold.",
        ),
        _table_row(
            "stopping",
            "batch_size",
            config.batch_size,
            "Campaign checkpoint size for batch-level stopping.",
        ),
        _table_row(
            "stopping",
            "n_min",
            config.n_min,
            "Minimum sample count before adaptive stopping can succeed.",
        ),
        _table_row(
            "stopping",
            "n_max",
            config.sample_count,
            "Maximum stopped-campaign sample budget.",
        ),
        _table_row(
            "stopping",
            "k_confirm",
            config.k_confirm,
            "Consecutive FWCI confirmations required by confirmed_fwci.",
        ),
        _table_row(
            "stopping",
            "asapy_threshold",
            config.asapy_threshold,
            "AsaPy-inspired relative-change threshold; distinct from FWCI epsilon.",
        ),
        _table_row(
            "caveat",
            "safe_scenario_language",
            (
                "Simplified synthetic bench results; fuel values are plausible diagnostics, "
                "not aircraft-performance evidence."
            ),
            "Use for Sandbox Aero v1 reporting and local review only.",
        ),
    ]
    table = pd.DataFrame(rows, columns=EXPERIMENTAL_CONFIGURATION_TABLE_COLUMNS)
    if table.empty:
        raise ValueError("experimental_configuration table must not be empty")
    return table


def build_method_comparison_table(reference_comparison: pd.DataFrame) -> pd.DataFrame:
    """Build Table 2 from reference-enriched stopped-campaign evidence."""
    _validate_reference_comparison(reference_comparison)
    table = reference_comparison.loc[:, METHOD_COMPARISON_TABLE_COLUMNS].copy()
    if table.empty:
        raise ValueError("method_comparison table must not be empty")
    return table


def _table_row(section: str, item: str, value: object, notes: str) -> dict[str, object]:
    return {
        "section": section,
        "item": item,
        "value": value,
        "notes": notes,
    }


def _format_range(sampling_range: SamplingRange, *, unit: str) -> str:
    return f"{sampling_range.lower:g} to {sampling_range.upper:g} {unit}"


def _format_stopping_methods() -> str:
    return "; ".join(
        f"{method} ({STOPPING_METHOD_ROLES[method]})"
        for method in DEFAULT_COMPARISON_STOPPING_METHODS
    )


def _validate_reference_comparison(reference_comparison: pd.DataFrame) -> None:
    if not isinstance(reference_comparison, pd.DataFrame):
        raise ValueError("reference_comparison must be a pandas DataFrame")

    missing_columns = [
        column
        for column in REFERENCE_COMPARISON_COLUMNS
        if column not in reference_comparison.columns
    ]
    if missing_columns:
        missing_columns_text = ", ".join(missing_columns)
        raise ValueError(
            "reference_comparison missing required columns: " f"{missing_columns_text}"
        )
    if reference_comparison.empty:
        raise ValueError("reference_comparison must not be empty")


__all__ = (
    "EXPERIMENTAL_CONFIGURATION_TABLE_COLUMNS",
    "METHOD_COMPARISON_TABLE_COLUMNS",
    "build_experimental_configuration_table",
    "build_method_comparison_table",
)
