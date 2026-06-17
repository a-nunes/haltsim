"""Vector PDF figure builders for article-ready reporting outputs."""

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import Final

import matplotlib
import pandas as pd
from matplotlib.backends.backend_pdf import FigureCanvasPdf
from matplotlib.figure import Figure
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle

from sandbox_aero.reporting.contracts import (
    CONCEPTUAL_SCENARIO_FIGURE_FILENAME,
    EXPERIMENTAL_CYCLE_FIGURE_FILENAME,
    PRIMARY_FIGURE_VARIANT_METHOD_COST_ERROR_COMPARISON,
    PRIMARY_FIGURE_VARIANT_RELATIVE_HALF_WIDTH_CONVERGENCE,
    PRIMARY_RESULT_FIGURE_FILENAME,
    SUPPORTED_PRIMARY_FIGURE_VARIANTS,
    ArticlePackageConfig,
)
from sandbox_aero.reporting.tables import METHOD_COMPARISON_TABLE_COLUMNS
from sandbox_aero.scenarios.route_scenario import (
    DEFAULT_ROUTE_DISTANCE_NM,
    DEFAULT_SCENARIO_LABEL,
)
from sandbox_aero.stopping.contracts import STOPPING_METHOD_ROLES

matplotlib.use("Agg", force=True)

FIGURE_ID_CONCEPTUAL_SCENARIO: Final = "figure_1"
FIGURE_ID_EXPERIMENTAL_CYCLE: Final = "figure_2"
FIGURE_ID_PRIMARY_RESULT: Final = "figure_3"

_SOURCE_CONCEPTUAL_CONTEXT: Final = "configuration_context"
_SOURCE_CYCLE_CONTEXT: Final = "package_workflow_context"
_SOURCE_METHOD_COMPARISON: Final = "table_2_method_comparison_or_reference_comparison"

PRIMARY_RESULT_FIELDS_BY_VARIANT: Final[Mapping[str, tuple[str, ...]]] = MappingProxyType(
    {
        PRIMARY_FIGURE_VARIANT_RELATIVE_HALF_WIDTH_CONVERGENCE: (
            "sampling_method",
            "stopping_method",
            "samples_used",
            "relative_half_width",
            "reference_absolute_error",
            "stop_reason",
            "final_state",
        ),
        PRIMARY_FIGURE_VARIANT_METHOD_COST_ERROR_COMPARISON: (
            "sampling_method",
            "stopping_method",
            "samples_used",
            "cost_reduction",
            "reference_absolute_error",
            "best_region_distance",
            "stop_reason",
            "final_state",
        ),
    }
)

FIGURE_TEXT_LABELS_BY_ID: Final[Mapping[str, tuple[str, ...]]] = MappingProxyType(
    {
        FIGURE_ID_CONCEPTUAL_SCENARIO: (
            "Simplified stochastic route bench",
            "Fixed 150 NM route",
            "Altitude alias",
            "Speed alias",
            "Synthetic wind and residual noise",
            "Repeated sampled executions",
            "Plausible fuel diagnostic",
        ),
        FIGURE_ID_EXPERIMENTAL_CYCLE: (
            "Scenario and aliases",
            "LHS / MC campaign sampling",
            "Batch execution",
            "Raw metrics",
            "Preprocessing and aggregation",
            "Stopping criteria",
            "Reference comparison",
            "Article outputs",
            "Campaign-level flow",
        ),
        FIGURE_ID_PRIMARY_RESULT: (
            "Primary result from reference-shaped evidence",
            "Final precision diagnostic",
            "Sample cost and reference error diagnostic",
            "Stop reason retained",
        ),
    }
)

_COLOR_BY_SAMPLING_METHOD: Final = MappingProxyType(
    {
        "lhs": "#2F6B9A",
        "mc": "#B65A32",
    }
)
_DEFAULT_COLOR: Final = "#5C677D"
_BOX_FACE_COLOR: Final = "#EEF3F8"
_BOX_EDGE_COLOR: Final = "#2B3A55"
_ARROW_COLOR: Final = "#536878"


@dataclass(frozen=True)
class FigureBuildResult:
    """Metadata for one generated article figure artifact."""

    figure_id: str
    path: Path
    filename: str
    source_data_label: str
    fields_used: tuple[str, ...] = ()
    primary_figure_variant: str | None = None

    def __post_init__(self) -> None:
        """Normalize paths and source-field containers without touching the filesystem."""
        object.__setattr__(self, "path", Path(self.path))
        object.__setattr__(self, "fields_used", tuple(self.fields_used))


def build_conceptual_scenario_figure(
    config: ArticlePackageConfig,
    output_dir: Path,
) -> FigureBuildResult:
    """Write Figure 1 as a conservative vector PDF scenario sketch."""
    _validate_config(config)
    path = _figure_path(output_dir, CONCEPTUAL_SCENARIO_FIGURE_FILENAME)
    figure, axis = _new_axis_figure(width=7.0, height=4.5)

    _draw_route(axis)
    _draw_concept_boxes(axis, config)
    _draw_repeated_execution_marks(axis)
    axis.text(
        0.5,
        0.94,
        "Simplified stochastic route bench",
        ha="center",
        va="center",
        fontsize=14,
        fontweight="bold",
        transform=axis.transAxes,
    )
    axis.text(
        0.5,
        0.06,
        (
            "Local Sandbox Aero v1 diagnostic: repeated sampled route executions, "
            "not operational evidence."
        ),
        ha="center",
        va="center",
        fontsize=8.5,
        color="#4B5563",
        transform=axis.transAxes,
    )

    _save_pdf(figure, path, title="Figure 1: conceptual scenario view")
    return FigureBuildResult(
        figure_id=FIGURE_ID_CONCEPTUAL_SCENARIO,
        path=path,
        filename=CONCEPTUAL_SCENARIO_FIGURE_FILENAME,
        source_data_label=_SOURCE_CONCEPTUAL_CONTEXT,
        fields_used=(
            "scenario_label",
            "route_distance_nm",
            "altitude_range_ft",
            "speed_range_kt",
            "uncertainty_sources",
        ),
    )


def build_experimental_cycle_figure(
    config: ArticlePackageConfig,
    output_dir: Path,
) -> FigureBuildResult:
    """Write Figure 2 as the campaign-level reporting flow diagram."""
    _validate_config(config)
    path = _figure_path(output_dir, EXPERIMENTAL_CYCLE_FIGURE_FILENAME)
    figure, axis = _new_axis_figure(width=9.0, height=4.8)

    labels = FIGURE_TEXT_LABELS_BY_ID[FIGURE_ID_EXPERIMENTAL_CYCLE][:-1]
    positions = _cycle_box_positions()
    for index, (label, position) in enumerate(zip(labels, positions, strict=True)):
        _draw_box(axis, position[0], position[1], 0.19, 0.16, label, fontsize=8.5)
        if index < len(positions) - 1:
            _draw_arrow_between(axis, position, positions[index + 1])

    axis.text(
        0.5,
        0.94,
        "Campaign-level experimental and reporting cycle",
        ha="center",
        va="center",
        fontsize=14,
        fontweight="bold",
        transform=axis.transAxes,
    )
    axis.text(
        0.5,
        0.07,
        (
            "Flow remains campaign-sampling based: batches, stopping diagnostics, "
            "empirical reference, and local article outputs."
        ),
        ha="center",
        va="center",
        fontsize=8.5,
        color="#4B5563",
        transform=axis.transAxes,
    )

    _save_pdf(figure, path, title="Figure 2: sandbox experimental cycle")
    return FigureBuildResult(
        figure_id=FIGURE_ID_EXPERIMENTAL_CYCLE,
        path=path,
        filename=EXPERIMENTAL_CYCLE_FIGURE_FILENAME,
        source_data_label=_SOURCE_CYCLE_CONTEXT,
        fields_used=(
            "sampling_methods",
            "stopping_methods",
            "evaluation_modes",
            "reference_mode",
            "required_exhibits",
        ),
    )


def build_primary_result_figure(
    config: ArticlePackageConfig,
    method_comparison: pd.DataFrame,
    output_dir: Path,
) -> FigureBuildResult:
    """Write the configured Figure 3 variant from method-comparison evidence."""
    _validate_config(config)
    variant = config.primary_figure_variant
    fields_used = primary_result_fields_for_variant(variant)
    _validate_method_comparison(method_comparison, required_columns=fields_used)

    path = _figure_path(output_dir, PRIMARY_RESULT_FIGURE_FILENAME)
    figure = Figure(figsize=(8.0, 5.0), constrained_layout=True)
    FigureCanvasPdf(figure)
    axis = figure.subplots()
    data = method_comparison.loc[:, fields_used].copy()

    if variant == PRIMARY_FIGURE_VARIANT_METHOD_COST_ERROR_COMPARISON:
        _draw_cost_error_primary_result(axis, data)
    else:
        _draw_relative_half_width_primary_result(axis, data, config=config)

    _save_pdf(figure, path, title="Figure 3: primary result figure")
    return FigureBuildResult(
        figure_id=FIGURE_ID_PRIMARY_RESULT,
        path=path,
        filename=PRIMARY_RESULT_FIGURE_FILENAME,
        source_data_label=_SOURCE_METHOD_COMPARISON,
        fields_used=fields_used,
        primary_figure_variant=variant,
    )


def build_required_article_figures(
    config: ArticlePackageConfig,
    method_comparison: pd.DataFrame,
    output_dir: Path,
) -> tuple[FigureBuildResult, ...]:
    """Write all three required article figures into one explicit directory."""
    return (
        build_conceptual_scenario_figure(config, output_dir),
        build_experimental_cycle_figure(config, output_dir),
        build_primary_result_figure(config, method_comparison, output_dir),
    )


def primary_result_fields_for_variant(primary_figure_variant: str) -> tuple[str, ...]:
    """Return source fields needed by one supported primary-result variant."""
    if primary_figure_variant not in SUPPORTED_PRIMARY_FIGURE_VARIANTS:
        supported_variants = ", ".join(sorted(SUPPORTED_PRIMARY_FIGURE_VARIANTS))
        raise ValueError(f"primary_figure_variant must be one of: {supported_variants}")
    return PRIMARY_RESULT_FIELDS_BY_VARIANT[primary_figure_variant]


def _new_axis_figure(*, width: float, height: float):
    figure = Figure(figsize=(width, height), constrained_layout=True)
    FigureCanvasPdf(figure)
    axis = figure.subplots()
    axis.set_xlim(0.0, 1.0)
    axis.set_ylim(0.0, 1.0)
    axis.set_axis_off()
    return figure, axis


def _draw_route(axis) -> None:
    _draw_arrow(axis, (0.15, 0.44), (0.84, 0.58), mutation_scale=20, linewidth=2.2)
    for x_value, y_value, label in (
        (0.13, 0.43, "origin"),
        (0.86, 0.59, "destination"),
    ):
        axis.add_patch(
            Circle(
                (x_value, y_value),
                radius=0.025,
                transform=axis.transAxes,
                facecolor="#FFFFFF",
                edgecolor=_BOX_EDGE_COLOR,
                linewidth=1.3,
            )
        )
        axis.text(x_value, y_value - 0.055, label, ha="center", va="center", fontsize=8)
    axis.text(
        0.5,
        0.55,
        f"fixed {DEFAULT_ROUTE_DISTANCE_NM:g} NM route\n{DEFAULT_SCENARIO_LABEL}",
        ha="center",
        va="bottom",
        fontsize=9,
        color=_BOX_EDGE_COLOR,
        transform=axis.transAxes,
    )


def _draw_concept_boxes(axis, config: ArticlePackageConfig) -> None:
    _draw_box(
        axis,
        0.10,
        0.72,
        0.25,
        0.12,
        f"Altitude alias\n{config.altitude_range.lower:g}–{config.altitude_range.upper:g} ft",
    )
    _draw_box(
        axis,
        0.38,
        0.72,
        0.25,
        0.12,
        f"Speed alias\n{config.speed_range.lower:g}–{config.speed_range.upper:g} kt",
    )
    _draw_box(
        axis,
        0.66,
        0.72,
        0.25,
        0.12,
        "Synthetic wind\nand residual noise",
    )
    _draw_box(
        axis,
        0.35,
        0.20,
        0.30,
        0.12,
        "Plausible fuel diagnostic\nper sampled execution",
    )
    for start in ((0.225, 0.72), (0.505, 0.72), (0.785, 0.72)):
        _draw_arrow(axis, start, (0.50, 0.61), mutation_scale=12, linewidth=1.0)
    _draw_arrow(axis, (0.50, 0.42), (0.50, 0.32), mutation_scale=12, linewidth=1.0)


def _draw_repeated_execution_marks(axis) -> None:
    for index, offset in enumerate((-0.045, 0.0, 0.045), start=1):
        axis.plot(
            [0.48 + offset, 0.52 + offset],
            [0.47, 0.51],
            color="#7C8DA5",
            linewidth=1.0,
            transform=axis.transAxes,
        )
        axis.text(
            0.50 + offset,
            0.40,
            f"sample {index}",
            ha="center",
            va="center",
            fontsize=7.5,
            color="#56657A",
            transform=axis.transAxes,
        )


def _cycle_box_positions() -> tuple[tuple[float, float], ...]:
    return (
        (0.06, 0.68),
        (0.30, 0.68),
        (0.54, 0.68),
        (0.78, 0.68),
        (0.78, 0.34),
        (0.54, 0.34),
        (0.30, 0.34),
        (0.06, 0.34),
    )


def _draw_relative_half_width_primary_result(
    axis,
    data: pd.DataFrame,
    *,
    config: ArticlePackageConfig,
) -> None:
    ordered = data.sort_values(
        ["sampling_method", "stopping_method", "samples_used"],
        kind="stable",
    ).reset_index(drop=True)
    values = _numeric_series(ordered, "relative_half_width", frame_name="method_comparison")
    samples = _numeric_series(ordered, "samples_used", frame_name="method_comparison")
    labels = _method_labels(ordered)
    colors = [_method_color(method) for method in ordered["sampling_method"]]
    positions = list(range(len(ordered)))

    axis.barh(positions, values, color=colors, alpha=0.82)
    axis.axvline(config.relative_epsilon, color="#2F4858", linestyle="--", linewidth=1.0)
    axis.set_yticks(positions, labels=labels)
    axis.invert_yaxis()
    axis.set_xlabel("Final relative CI half-width")
    axis.set_title("Primary result: final precision by method")
    _annotate_horizontal_bars(axis, ordered, values, samples)
    axis.text(
        config.relative_epsilon,
        -0.75,
        "FWCI threshold",
        ha="center",
        va="center",
        fontsize=8,
        color="#2F4858",
    )
    _add_primary_result_note(
        axis,
        "Source: method-comparison/reference evidence; diagnostic view only.",
    )


def _draw_cost_error_primary_result(axis, data: pd.DataFrame) -> None:
    ordered = data.sort_values(
        ["sampling_method", "stopping_method", "samples_used"],
        kind="stable",
    ).reset_index(drop=True)
    cost_reduction = _numeric_series(ordered, "cost_reduction", frame_name="method_comparison")
    reference_error = _numeric_series(
        ordered,
        "reference_absolute_error",
        frame_name="method_comparison",
    )
    best_region_distance = _numeric_series(
        ordered,
        "best_region_distance",
        frame_name="method_comparison",
    )
    sizes = 80.0 + (best_region_distance.fillna(0.0) * 360.0)
    colors = [_method_color(method) for method in ordered["sampling_method"]]

    axis.scatter(cost_reduction, reference_error, s=sizes, c=colors, alpha=0.82)
    axis.set_xlabel("Sample cost reduction vs empirical reference")
    axis.set_ylabel("Absolute error vs empirical reference")
    axis.set_title("Primary result: cost and reference-error diagnostic")
    _annotate_points(axis, ordered, cost_reduction, reference_error)
    _add_primary_result_note(
        axis,
        "Point size follows best-region distance; stop reason is retained.",
    )


def _annotate_horizontal_bars(
    axis,
    data: pd.DataFrame,
    values: pd.Series,
    samples: pd.Series,
) -> None:
    max_value = max(float(values.max()), 0.001)
    for position, row in data.iterrows():
        label = f"n={int(samples.iloc[position])}; {row['stop_reason']}"
        axis.text(
            float(values.iloc[position]) + max_value * 0.02,
            position,
            label,
            va="center",
            fontsize=7.8,
            color="#374151",
        )


def _annotate_points(
    axis,
    data: pd.DataFrame,
    cost_reduction: pd.Series,
    reference_error: pd.Series,
) -> None:
    for position, row in data.iterrows():
        axis.annotate(
            _method_label(row),
            (float(cost_reduction.iloc[position]), float(reference_error.iloc[position])),
            xytext=(5, 4),
            textcoords="offset points",
            fontsize=7.5,
        )


def _add_primary_result_note(axis, text: str) -> None:
    axis.grid(True, axis="both", color="#E5E7EB", linewidth=0.8)
    axis.text(
        0.0,
        -0.17,
        text,
        ha="left",
        va="center",
        fontsize=8,
        color="#4B5563",
        transform=axis.transAxes,
    )


def _draw_box(
    axis,
    x_value: float,
    y_value: float,
    width: float,
    height: float,
    text: str,
    *,
    fontsize=9.0,
) -> None:
    axis.add_patch(
        Rectangle(
            (x_value, y_value),
            width,
            height,
            transform=axis.transAxes,
            facecolor=_BOX_FACE_COLOR,
            edgecolor=_BOX_EDGE_COLOR,
            linewidth=1.1,
        )
    )
    axis.text(
        x_value + width / 2.0,
        y_value + height / 2.0,
        text,
        ha="center",
        va="center",
        fontsize=fontsize,
        color="#1F2937",
        transform=axis.transAxes,
    )


def _draw_arrow_between(axis, start: tuple[float, float], end: tuple[float, float]) -> None:
    start_x = start[0] + 0.19
    start_y = start[1] + 0.08
    end_x = end[0]
    end_y = end[1] + 0.08
    if end[0] < start[0]:
        start_x = start[0]
        end_x = end[0] + 0.19
    if end[1] < start[1]:
        start_x = start[0] + 0.095
        start_y = start[1]
        end_x = end[0] + 0.095
        end_y = end[1] + 0.16
    _draw_arrow(axis, (start_x, start_y), (end_x, end_y), mutation_scale=12, linewidth=1.0)


def _draw_arrow(
    axis,
    start: tuple[float, float],
    end: tuple[float, float],
    *,
    mutation_scale: float,
    linewidth: float,
) -> None:
    axis.add_patch(
        FancyArrowPatch(
            start,
            end,
            arrowstyle="-|>",
            mutation_scale=mutation_scale,
            linewidth=linewidth,
            color=_ARROW_COLOR,
            transform=axis.transAxes,
        )
    )


def _method_labels(data: pd.DataFrame) -> list[str]:
    return [_method_label(row) for _, row in data.iterrows()]


def _method_label(row: pd.Series) -> str:
    method_role = STOPPING_METHOD_ROLES.get(row["stopping_method"])
    role_suffix = f"\n{method_role}" if method_role else ""
    return f"{str(row['sampling_method']).upper()} / {row['stopping_method']}{role_suffix}"


def _method_color(method: object) -> str:
    return _COLOR_BY_SAMPLING_METHOD.get(str(method), _DEFAULT_COLOR)


def _validate_config(config: ArticlePackageConfig) -> None:
    if not isinstance(config, ArticlePackageConfig):
        raise ValueError("config must be an ArticlePackageConfig")


def _validate_method_comparison(
    method_comparison: pd.DataFrame,
    *,
    required_columns: tuple[str, ...],
) -> None:
    if not isinstance(method_comparison, pd.DataFrame):
        raise ValueError("method_comparison must be a pandas DataFrame")
    missing_columns = [
        column for column in required_columns if column not in method_comparison.columns
    ]
    if missing_columns:
        missing_text = ", ".join(missing_columns)
        raise ValueError(f"method_comparison missing required columns: {missing_text}")
    if method_comparison.empty:
        raise ValueError("method_comparison must not be empty")
    _validate_table_shape(method_comparison)


def _validate_table_shape(method_comparison: pd.DataFrame) -> None:
    missing_columns = [
        column
        for column in METHOD_COMPARISON_TABLE_COLUMNS
        if column not in method_comparison.columns
    ]
    if missing_columns:
        missing_text = ", ".join(missing_columns)
        raise ValueError(f"method_comparison missing Table 2 linkage columns: {missing_text}")


def _numeric_series(frame: pd.DataFrame, column: str, *, frame_name: str) -> pd.Series:
    try:
        values = pd.to_numeric(frame[column], errors="raise")
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{frame_name}.{column} must be numeric") from exc
    if values.isna().any():
        raise ValueError(f"{frame_name}.{column} must not contain missing values")
    return values.astype(float)


def _figure_path(output_dir: Path, filename: str) -> Path:
    if not isinstance(output_dir, Path):
        raise ValueError("output_dir must be a pathlib.Path")
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir / filename


def _save_pdf(figure: Figure, path: Path, *, title: str) -> None:
    figure.savefig(
        path,
        format="pdf",
        bbox_inches="tight",
        metadata={
            "Title": title,
            "Creator": "sandbox-aero reporting",
        },
    )
    figure.clear()


__all__ = (
    "FIGURE_ID_CONCEPTUAL_SCENARIO",
    "FIGURE_ID_EXPERIMENTAL_CYCLE",
    "FIGURE_ID_PRIMARY_RESULT",
    "FIGURE_TEXT_LABELS_BY_ID",
    "FigureBuildResult",
    "PRIMARY_RESULT_FIELDS_BY_VARIANT",
    "build_conceptual_scenario_figure",
    "build_experimental_cycle_figure",
    "build_primary_result_figure",
    "build_required_article_figures",
    "primary_result_fields_for_variant",
)
