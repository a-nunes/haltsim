"""Persist Monte Carlo campaign inputs without executing a scenario."""

import hashlib
import json
from dataclasses import asdict, dataclass, replace
from pathlib import Path

import numpy as np
import pandas as pd

from sandbox_aero.sampling.plans import (
    SAMPLE_SEED_MAX_EXCLUSIVE,
    SAMPLING_PLAN_COLUMNS,
    SamplingPlanConfig,
    generate_sampling_plan,
)

CAMPAIGN_PLAN_COLUMNS = ["campaign_id", "campaign_seed", *SAMPLING_PLAN_COLUMNS]
PLAN_FORMAT_VERSION = 1


@dataclass(frozen=True)
class CampaignPlansConfig:
    """Generate numbered campaigns using consecutive seeds from the base plan seed."""

    campaign_count: int
    plan_config: SamplingPlanConfig

    def __post_init__(self) -> None:
        if isinstance(self.campaign_count, bool) or not isinstance(self.campaign_count, int):
            raise ValueError("campaign_count must be an integer")
        if self.campaign_count <= 0:
            raise ValueError("campaign_count must be positive")
        if not isinstance(self.plan_config, SamplingPlanConfig):
            raise ValueError("plan_config must be a SamplingPlanConfig")
        if self.plan_config.sampling_method != "mc":
            raise ValueError("persisted campaign plans currently support only mc")
        if self.plan_config.altitude_range.lower <= 0 or self.plan_config.speed_range.lower <= 0:
            raise ValueError("campaign input ranges must be positive")
        final_seed = self.plan_config.seed + self.campaign_count - 1
        if final_seed > np.iinfo(np.int64).max:
            raise ValueError("campaign seeds must fit in a non-negative int64")


def write_campaign_plans(config: CampaignPlansConfig, output_dir: Path) -> tuple[Path, ...]:
    """Create a new directory of CSV plans and a manifest; refuse existing directories.

    No simulations are executed. A manifest is written only after all plans succeed.
    If writing fails, partial files remain for inspection, without a complete manifest.
    """
    if not isinstance(config, CampaignPlansConfig):
        raise ValueError("config must be a CampaignPlansConfig")
    output_dir.mkdir(parents=True, exist_ok=False)
    paths = []
    artifacts = []
    for campaign_id in range(1, config.campaign_count + 1):
        campaign_seed = config.plan_config.seed + campaign_id - 1
        plan = generate_sampling_plan(replace(config.plan_config, seed=campaign_seed))
        plan.insert(0, "campaign_seed", campaign_seed)
        plan.insert(0, "campaign_id", campaign_id)
        path = output_dir / f"campaign_{campaign_id:04d}.csv"
        plan.to_csv(path, index=False, mode="x", float_format="%.17g", lineterminator="\n")
        paths.append(path)
        artifacts.append(
            {"file": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
        )
    manifest = {
        "plan_format_version": PLAN_FORMAT_VERSION,
        "generator": "sandbox_aero.sampling.plans.generate_sampling_plan",
        "seed_policy": "campaign_seed = base_seed + campaign_id - 1",
        "config": asdict(config),
        "artifacts": artifacts,
    }
    with (output_dir / "manifest.json").open("x", encoding="utf-8") as stream:
        json.dump(manifest, stream, indent=2, allow_nan=False)
        stream.write("\n")
    return tuple(paths)


def load_campaign_plan(path: Path) -> pd.DataFrame:
    """Load one saved MC plan, preserving row order, float values and execution seeds.

    Validate the CSV boundary; never regenerate or execute the samples. Additional
    campaign columns can be retained when passing the frame to a batch executor.
    """
    integer_columns = ("campaign_id", "campaign_seed", "sample_id", "seed")
    try:
        plan = pd.read_csv(
            path,
            dtype={column: str for column in integer_columns},
            float_precision="round_trip",
        )
    except (pd.errors.ParserError, pd.errors.EmptyDataError) as error:
        raise ValueError(f"invalid campaign plan CSV: {error}") from error
    if list(plan.columns) != CAMPAIGN_PLAN_COLUMNS:
        raise ValueError(f"campaign plan columns must be {CAMPAIGN_PLAN_COLUMNS}")
    if plan.empty or plan.isna().any().any():
        raise ValueError("campaign plan must contain rows without missing values")
    for column in integer_columns:
        _validate_integer_column(plan, column)
    if plan["campaign_id"].nunique() != 1 or plan["campaign_id"].iloc[0] < 1:
        raise ValueError("campaign_id must be one positive integer per file")
    if plan["campaign_seed"].nunique() != 1:
        raise ValueError("campaign_seed must be constant within a file")
    if not plan["sampling_method"].eq("mc").all():
        raise ValueError("campaign plan sampling_method must be mc")
    if not np.array_equal(plan["sample_id"], np.arange(1, len(plan) + 1)):
        raise ValueError("sample_id must be ordered consecutive integers starting at 1")
    if not plan["seed"].lt(SAMPLE_SEED_MAX_EXCLUSIVE).all():
        raise ValueError("execution seed is outside the sampling generator range")
    for column in ("altitude_ft", "speed_kt"):
        try:
            values = pd.to_numeric(plan[column], errors="raise").astype(float)
        except (ValueError, TypeError) as error:
            raise ValueError(f"{column} must contain positive finite numbers") from error
        if not (np.isfinite(values) & (values > 0)).all():
            raise ValueError(f"{column} must contain positive finite numbers")
        plan[column] = values
    return plan


def _validate_integer_column(plan: pd.DataFrame, column: str) -> None:
    values = plan[column]
    if not values.str.fullmatch(r"[0-9]+").all():
        raise ValueError(f"{column} must contain non-negative integers")
    integers = values.map(int)
    if not integers.le(np.iinfo(np.int64).max).all():
        raise ValueError(f"{column} must fit in int64")
    plan[column] = integers.astype("int64")
