"""Generate the final-sample-count boxplot used in the SIGE 2026 article."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Final

import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import rcParams  # noqa: E402

DEFAULT_INPUT_CSV: Final = Path(
    "outputs/empirical_coverage/lhs_truth_n100000_budget300_batch3/campaign_results.csv"
)
DEFAULT_OUTPUT_STEM: Final = Path("outputs/article_figures/boxplot_amostras_final_v2")
REQUIRED_COLUMNS: Final = ("sampling_method", "stopping_method", "samples_used")
STOPPING_ORDER: Final = (
    "fixed_budget",
    "naive_fwci",
    "confirmed_fwci",
    "asapy_relative_change",
)
STOPPING_LABELS: Final = (
    "Orçamento\nfixo",
    "FWCI\nelementar",
    "FWCI\nconfirmado",
    "Estabilização\nrelativa",
)
SAMPLING_METHODS: Final = ("lhs", "mc")
PANEL_TITLES: Final = {"lhs": "LHS", "mc": "MC"}
LINE_COLORS: Final = {"lhs": "#1F5F8B", "mc": "#B45A32"}
FILL_COLORS: Final = {"lhs": "#DCEAF4", "mc": "#F2DDD3"}


def main() -> None:
    args = parse_args()
    campaign_results = load_campaign_results(args.input_csv)
    output_paths = build_boxplot(campaign_results, args.output_stem)

    for path in output_paths:
        print(path)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate the article boxplot for final samples by stopping criterion."
    )
    parser.add_argument(
        "--input-csv",
        type=Path,
        default=DEFAULT_INPUT_CSV,
        help=f"Campaign results CSV. Default: {DEFAULT_INPUT_CSV}",
    )
    parser.add_argument(
        "--output-stem",
        type=Path,
        default=DEFAULT_OUTPUT_STEM,
        help=(
            "Output path without extension. PNG, SVG and PDF files are written. "
            f"Default: {DEFAULT_OUTPUT_STEM}"
        ),
    )
    return parser.parse_args()


def load_campaign_results(csv_path: Path) -> pd.DataFrame:
    if not csv_path.exists():
        raise FileNotFoundError(f"input CSV not found: {csv_path}")

    campaign_results = pd.read_csv(csv_path)
    missing_columns = set(REQUIRED_COLUMNS) - set(campaign_results.columns)
    if missing_columns:
        missing = ", ".join(sorted(missing_columns))
        raise ValueError(f"input CSV is missing required columns: {missing}")

    return campaign_results


def build_boxplot(campaign_results: pd.DataFrame, output_stem: Path) -> tuple[Path, Path, Path]:
    configure_plot_style()
    output_stem.parent.mkdir(parents=True, exist_ok=True)

    fig, axes = plt.subplots(1, 2, figsize=(10.8, 7.2), sharey=True)
    fig.patch.set_facecolor("white")

    for ax, sampling_method in zip(axes, SAMPLING_METHODS, strict=True):
        add_sampling_panel(ax, campaign_results, sampling_method)

    axes[0].set_ylabel("Número final de amostras")
    fig.subplots_adjust(left=0.085, right=0.985, bottom=0.17, top=0.92, wspace=0.08)

    output_paths = (
        output_stem.with_suffix(".png"),
        output_stem.with_suffix(".svg"),
        output_stem.with_suffix(".pdf"),
    )
    for output_path in output_paths:
        fig.savefig(output_path, bbox_inches="tight", facecolor="white")

    plt.close(fig)
    return output_paths


def configure_plot_style() -> None:
    rcParams.update(
        {
            "font.family": "DejaVu Serif",
            "axes.titlesize": 18,
            "axes.labelsize": 16,
            "xtick.labelsize": 11,
            "ytick.labelsize": 11,
            "figure.dpi": 160,
            "savefig.dpi": 400,
        }
    )


def add_sampling_panel(ax: plt.Axes, campaign_results: pd.DataFrame, sampling_method: str) -> None:
    subset = campaign_results.loc[campaign_results["sampling_method"] == sampling_method]
    data = [
        subset.loc[subset["stopping_method"] == criterion, "samples_used"].to_numpy()
        for criterion in STOPPING_ORDER
    ]
    color = LINE_COLORS[sampling_method]
    fill = FILL_COLORS[sampling_method]

    ax.boxplot(
        data,
        positions=range(1, len(STOPPING_ORDER) + 1),
        widths=0.52,
        patch_artist=True,
        showmeans=True,
        showfliers=False,
        meanprops={
            "marker": "D",
            "markerfacecolor": color,
            "markeredgecolor": color,
            "markersize": 6.2,
            "zorder": 4,
        },
        boxprops={
            "facecolor": fill,
            "edgecolor": color,
            "linewidth": 1.25,
            "alpha": 0.68,
        },
        medianprops={"color": "#111827", "linewidth": 1.75},
        whiskerprops={"color": color, "linewidth": 1.05},
        capprops={"color": color, "linewidth": 1.05},
    )

    ax.set_title(PANEL_TITLES[sampling_method], color=color, fontweight="bold", pad=11)
    ax.set_xticks(range(1, len(STOPPING_ORDER) + 1))
    ax.set_xticklabels(STOPPING_LABELS)
    ax.set_xlim(0.55, 4.45)
    ax.set_ylim(90, 310)
    ax.set_yticks([100, 150, 200, 250, 300])

    add_reference_lines(ax)
    style_axes(ax)


def add_reference_lines(ax: plt.Axes) -> None:
    ax.axhline(300, color="#9CA3AF", linestyle="--", linewidth=1.0, zorder=1)
    ax.axhline(102, color="#9CA3AF", linestyle=(0, (1, 2.2)), linewidth=0.95, zorder=1)
    ax.text(
        4.38,
        297.2,
        "n máx. = 300",
        ha="right",
        va="top",
        fontsize=10.2,
        color="#6B7280",
        style="italic",
    )
    ax.text(
        4.38,
        106.2,
        "primeiro elegível = 102",
        ha="right",
        va="bottom",
        fontsize=10.2,
        color="#6B7280",
        style="italic",
    )


def style_axes(ax: plt.Axes) -> None:
    ax.grid(axis="y", color="#D8DEE7", linestyle=(0, (1, 3)), linewidth=0.85)
    ax.grid(axis="x", visible=False)
    ax.set_axisbelow(True)
    ax.tick_params(axis="both", colors="#111111", length=4, width=0.8, pad=5)
    for spine in ax.spines.values():
        spine.set_color("#2F3338")
        spine.set_linewidth(0.9)


if __name__ == "__main__":
    main()
