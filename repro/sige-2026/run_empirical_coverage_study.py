"""Run a local multi-seed empirical coverage study for Sandbox Aero."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from math import isfinite, sqrt
from pathlib import Path
from typing import Final

import numpy as np
import pandas as pd

from sandbox_aero.experiments.campaign_runner import CampaignConfig, CampaignResult, run_campaign
from sandbox_aero.experiments.procedure_execution import Observation, SampleInput
from sandbox_aero.models.aerodynamics import (
    DEFAULT_REFERENCE_ALTITUDE_FT,
    DEFAULT_REFERENCE_SPEED_KT,
    DragPolarConfig,
)
from sandbox_aero.models.atmosphere import DEFAULT_DENSITY_SCALE_HEIGHT_FT
from sandbox_aero.models.route_fuel import (
    DEFAULT_SYNTHETIC_THRUST_SPECIFIC_FACTOR,
    RouteFuelConfig,
)
from sandbox_aero.models.stochastic import ResidualNoiseConfig, WindModelConfig
from sandbox_aero.sampling import SamplingPlanConfig, generate_sampling_plan
from sandbox_aero.sampling.recorded_trajectory import RecordedTrajectory
from sandbox_aero.scenarios.route_scenario import DEFAULT_ROUTE_DISTANCE_NM
from sandbox_aero.stopping.asapy_inspired_procedure import (
    AsapyInspiredConfig,
    AsapyInspiredProcedure,
)
from sandbox_aero.stopping.confirmed_fwci_procedure import (
    ConfirmedFWCIConfig,
    ConfirmedFWCIProcedure,
)
from sandbox_aero.stopping.criteria import fwci_precision_is_reached
from sandbox_aero.stopping.fixed_budget_procedure import FixedBudgetConfig, FixedBudgetProcedure
from sandbox_aero.stopping.naive_fwci_procedure import NaiveFWCIConfig, NaiveFWCIProcedure
from sandbox_aero.stopping.procedures import Procedure
from sandbox_aero.stopping.statistics import CheckpointEvidence, calculate_checkpoint_evidence

# Published study parameters (SIGE 2026); kept here so the package can evolve freely.
DEFAULT_CONFIDENCE_LEVEL: Final = 0.95
DEFAULT_RELATIVE_EPSILON: Final = 0.02
DEFAULT_K_CONFIRM: Final = 2
DEFAULT_ASAPY_THRESHOLD: Final = 0.02
SCENARIO_ID: Final = "synthetic-route-model-v1"
EVALUATION_MODE_OPERATIONAL_STOP: Final = "operational_stop"
FINAL_STATE_STOPPED: Final = "stopped"
FINAL_STATE_N_MAX_REACHED: Final = "n_max_reached"
REFERENCE_KIND_EMPIRICAL_HIGH_SAMPLING_APPROXIMATION: Final = (
    "empirical_high_sampling_approximation"
)
STOPPING_METHODS: Final = ("fixed_budget", "naive_fwci", "confirmed_fwci", "asapy_relative_change")
# Roles exactly as published in the article data; not methodology v0.3 roles.
PUBLISHED_METHOD_ROLES: Final = {
    "fixed_budget": "baseline",
    "naive_fwci": "baseline",
    "confirmed_fwci": "recommended_initial_operational_criterion",
    "asapy_relative_change": "heuristic_baseline",
}
SAMPLE_RESULT_COLUMNS: Final = (
    "sampling_method",
    "batch_id",
    "sample_id",
    "seed",
    "altitude_ft",
    "speed_kt",
    "fuel_consumed",
    "time_of_flight",
    "wind_component_kt",
    "noise_factor",
    "base_fuel_consumed",
    "ground_speed_kt",
    "lift_drag_ratio",
)
FINAL_COMPARISON_COLUMNS: Final = (
    "sampling_method",
    "evaluation_mode",
    "stopping_method",
    "method_role",
    "final_state",
    "stop_reason",
    "samples_used",
    "batches_used",
    "final_mean_estimate",
    "ci_lower",
    "ci_upper",
    "ci_half_width",
    "relative_half_width",
    "relative_change",
    "confirmation_count",
    "confidence_level",
    "relative_epsilon",
    "asapy_threshold",
    "n_min",
    "n_max",
    "k_confirm",
)

DEFAULT_CAMPAIGN_COUNT: Final = 1000
DEFAULT_REFERENCE_SAMPLE_COUNT: Final = 100_000
DEFAULT_REFERENCE_SAMPLING_METHOD: Final = "lhs"
DEFAULT_SAMPLING_METHODS: Final = ("lhs", "mc")
DEFAULT_SAMPLE_COUNT: Final = 300
DEFAULT_FIXED_BUDGET: Final = 300
DEFAULT_N_MIN: Final = 100
DEFAULT_BATCH_SIZE: Final = 3
DEFAULT_CAMPAIGN_SEED_START: Final = 2026
DEFAULT_REFERENCE_SEED: Final = 3026
DEFAULT_OUTPUT_DIR: Final = Path("outputs/empirical_coverage/lhs_truth_n100000_budget300_batch3")
REFERENCE_RESULTS_FILENAME: Final = "reference_results.csv"
CAMPAIGN_RESULTS_FILENAME: Final = "campaign_results.csv"
COVERAGE_ANALYSIS_FILENAME: Final = "coverage_analysis.csv"

REFERENCE_METADATA_COLUMNS: Final = (
    "reference_id",
    "reference_kind",
    "reference_sampling_method",
    "reference_sample_count",
    "reference_seed",
    "reference_mean_fuel_consumed",
    "reference_min_fuel_consumed",
)
CAMPAIGN_METADATA_COLUMNS: Final = (
    "campaign_id",
    "campaign_seed",
    "planned_sample_count",
    "planned_batch_size",
    "fixed_budget",
)
REFERENCE_METRIC_COLUMNS: Final = (
    "reference_error",
    "reference_absolute_error",
    "reference_relative_error",
    "reference_absolute_relative_error",
    "ci_contains_reference_mean",
    "reference_error_within_ci_half_width",
    "reference_error_to_ci_half_width_ratio",
    "ci_width",
    "precision_target_met",
    "coverage_and_precision_met",
)
CAMPAIGN_RESULT_COLUMNS: Final = (
    CAMPAIGN_METADATA_COLUMNS
    + FINAL_COMPARISON_COLUMNS
    + REFERENCE_METADATA_COLUMNS
    + REFERENCE_METRIC_COLUMNS
)
COVERAGE_ANALYSIS_COLUMNS: Final = (
    "sampling_method",
    "stopping_method",
    "method_role",
    "reference_sampling_method",
    "reference_sample_count",
    "campaign_count",
    "ci_contains_reference_mean_count",
    "ci_contains_reference_mean_rate",
    "expected_nominal_coverage",
    "coverage_rate_minus_nominal",
    "coverage_rate_standard_error",
    "precision_target_met_count",
    "precision_target_met_rate",
    "coverage_and_precision_met_count",
    "coverage_and_precision_met_rate",
    "mean_reference_error",
    "mean_reference_absolute_error",
    "median_reference_absolute_error",
    "rmse_reference_error",
    "p95_reference_absolute_error",
    "mean_reference_absolute_relative_error",
    "mean_ci_half_width",
    "median_ci_half_width",
    "mean_relative_half_width",
    "median_relative_half_width",
    "mean_samples_used",
    "median_samples_used",
    "min_samples_used",
    "max_samples_used",
    "mean_batches_used",
    "n_max_reached_count",
    "n_max_reached_rate",
)


@dataclass(frozen=True)
class EmpiricalCoverageStudyConfig:
    """Configuration for the local empirical coverage study."""

    campaign_count: int = DEFAULT_CAMPAIGN_COUNT
    reference_sample_count: int = DEFAULT_REFERENCE_SAMPLE_COUNT
    reference_sampling_method: str = DEFAULT_REFERENCE_SAMPLING_METHOD
    sampling_methods: tuple[str, ...] = DEFAULT_SAMPLING_METHODS
    sample_count: int = DEFAULT_SAMPLE_COUNT
    fixed_budget: int = DEFAULT_FIXED_BUDGET
    n_min: int = DEFAULT_N_MIN
    batch_size: int = DEFAULT_BATCH_SIZE
    campaign_seed_start: int = DEFAULT_CAMPAIGN_SEED_START
    reference_seed: int = DEFAULT_REFERENCE_SEED
    confidence_level: float = DEFAULT_CONFIDENCE_LEVEL
    relative_epsilon: float = DEFAULT_RELATIVE_EPSILON
    k_confirm: int = DEFAULT_K_CONFIRM
    asapy_threshold: float = DEFAULT_ASAPY_THRESHOLD
    output_dir: Path = DEFAULT_OUTPUT_DIR

    def __post_init__(self) -> None:
        """Validate local study parameters before expensive execution starts."""
        _validate_positive_integer("campaign_count", self.campaign_count)
        _validate_positive_integer("reference_sample_count", self.reference_sample_count)
        _validate_positive_integer("sample_count", self.sample_count)
        _validate_positive_integer("fixed_budget", self.fixed_budget)
        _validate_positive_integer("n_min", self.n_min)
        _validate_positive_integer("batch_size", self.batch_size)
        _validate_integer("campaign_seed_start", self.campaign_seed_start)
        _validate_integer("reference_seed", self.reference_seed)
        _validate_probability("confidence_level", self.confidence_level)
        _validate_positive_finite_number("relative_epsilon", self.relative_epsilon)
        _validate_positive_integer("k_confirm", self.k_confirm)
        _validate_positive_finite_number("asapy_threshold", self.asapy_threshold)
        if self.reference_sampling_method != DEFAULT_REFERENCE_SAMPLING_METHOD:
            raise ValueError("reference_sampling_method must be 'lhs' for this study")
        if not self.sampling_methods:
            raise ValueError("sampling_methods must not be empty")
        if len(set(self.sampling_methods)) != len(self.sampling_methods):
            raise ValueError("sampling_methods must not contain duplicate values")
        if self.fixed_budget > self.sample_count:
            raise ValueError("fixed_budget must be less than or equal to sample_count")
        if self.n_min > self.sample_count:
            raise ValueError("n_min must be less than or equal to sample_count")
        if self.sample_count % self.batch_size != 0:
            raise ValueError("sample_count must be divisible by batch_size")
        if self.fixed_budget % self.batch_size != 0:
            raise ValueError("fixed_budget must be divisible by batch_size")
        if not isinstance(self.output_dir, Path):
            object.__setattr__(self, "output_dir", Path(self.output_dir))


@dataclass(frozen=True)
class ReferenceTruth:
    """Reference mean and traceability metadata for the local study."""

    reference_id: str
    reference_kind: str
    reference_sampling_method: str
    reference_sample_count: int
    reference_seed: int
    reference_mean_fuel_consumed: float
    reference_min_fuel_consumed: float


@dataclass(frozen=True)
class EmpiricalCoverageStudyResult:
    """In-memory outputs produced by the empirical coverage study."""

    reference_truth: ReferenceTruth
    reference_results: pd.DataFrame
    campaign_results: pd.DataFrame
    coverage_analysis: pd.DataFrame


@dataclass(frozen=True)
class EmpiricalCoverageOutputPaths:
    """Filesystem paths written by the local study script."""

    reference_results_csv: Path
    campaign_results_csv: Path
    coverage_analysis_csv: Path


def build_empirical_coverage_study(
    config: EmpiricalCoverageStudyConfig,
) -> EmpiricalCoverageStudyResult:
    """Build reference, campaign-level rows, and aggregate coverage analysis in memory."""
    reference_truth, reference_results = build_lhs_reference_evidence(config)
    campaign_results = build_campaign_results(config, reference_truth)
    coverage_analysis = build_coverage_analysis(campaign_results)
    return EmpiricalCoverageStudyResult(
        reference_truth=reference_truth,
        reference_results=reference_results,
        campaign_results=campaign_results,
        coverage_analysis=coverage_analysis,
    )


def build_lhs_reference(config: EmpiricalCoverageStudyConfig) -> ReferenceTruth:
    """Generate summary metadata for the shared high-sampling LHS reference."""
    reference_truth, _ = build_lhs_reference_evidence(config)
    return reference_truth


def build_lhs_reference_evidence(
    config: EmpiricalCoverageStudyConfig,
) -> tuple[ReferenceTruth, pd.DataFrame]:
    """Generate the shared LHS reference summary and all sample-level observations."""
    plan = generate_sampling_plan(
        SamplingPlanConfig(
            sampling_method=config.reference_sampling_method,
            sample_count=config.reference_sample_count,
            seed=config.reference_seed,
        )
    )
    reference_results = _build_vectorized_sample_results(plan, config.batch_size)
    fuel_values = pd.to_numeric(reference_results["fuel_consumed"], errors="raise")
    reference_truth = ReferenceTruth(
        reference_id=_reference_id(
            sampling_method=config.reference_sampling_method,
            sample_count=config.reference_sample_count,
            seed=config.reference_seed,
        ),
        reference_kind=REFERENCE_KIND_EMPIRICAL_HIGH_SAMPLING_APPROXIMATION,
        reference_sampling_method=config.reference_sampling_method,
        reference_sample_count=config.reference_sample_count,
        reference_seed=config.reference_seed,
        reference_mean_fuel_consumed=float(fuel_values.mean()),
        reference_min_fuel_consumed=float(fuel_values.min()),
    )
    return reference_truth, reference_results


def build_campaign_results(
    config: EmpiricalCoverageStudyConfig,
    reference_truth: ReferenceTruth,
) -> pd.DataFrame:
    """Run all campaign seeds and return the long campaign result table."""
    campaign_frames: list[pd.DataFrame] = []
    for campaign_id in range(1, config.campaign_count + 1):
        campaign_seed = config.campaign_seed_start + campaign_id - 1
        for sampling_method in config.sampling_methods:
            campaign_frames.append(
                run_single_campaign(
                    config,
                    campaign_id=campaign_id,
                    campaign_seed=campaign_seed,
                    sampling_method=sampling_method,
                    reference_truth=reference_truth,
                )
            )

    return pd.concat(campaign_frames, ignore_index=True).loc[:, CAMPAIGN_RESULT_COLUMNS]


def run_single_campaign(
    config: EmpiricalCoverageStudyConfig,
    *,
    campaign_id: int,
    campaign_seed: int,
    sampling_method: str,
    reference_truth: ReferenceTruth,
) -> pd.DataFrame:
    """Run one method/seed campaign and enrich operational-stop rows with reference metrics."""
    plan = generate_sampling_plan(
        SamplingPlanConfig(
            sampling_method=sampling_method,
            sample_count=config.sample_count,
            seed=campaign_seed,
        )
    )
    samples = _build_vectorized_sample_results(plan, config.batch_size)
    responses = samples["fuel_consumed"].to_numpy(dtype=float)
    # Responses are computed once and replayed to each procedure (operational stop).
    trajectory = RecordedTrajectory(
        tuple(
            Observation(SampleInput(campaign_id, campaign_seed, int(sid), int(seed), None), y, None)
            for sid, seed, y in zip(samples["sample_id"], samples["seed"], responses, strict=True)
        )
    )
    rows = []
    for stopping_method in STOPPING_METHODS:
        result = run_campaign(
            CampaignConfig(
                campaign_id, campaign_seed, SCENARIO_ID, stopping_method, config.sample_count
            ),
            source=trajectory.source(),
            executor=trajectory.execute,
            procedure=_build_procedure(stopping_method, config),
        )
        rows.append(_final_row(result, responses, sampling_method=sampling_method, config=config))
    final_comparison = pd.DataFrame(rows, columns=FINAL_COMPARISON_COLUMNS)
    with_metadata = _add_campaign_metadata(
        final_comparison,
        campaign_id=campaign_id,
        campaign_seed=campaign_seed,
        config=config,
    )
    return _add_reference_metrics(with_metadata, reference_truth)


def build_coverage_analysis(campaign_results: pd.DataFrame) -> pd.DataFrame:
    """Aggregate coverage, error, precision, and cost metrics by method and criterion."""
    _validate_campaign_results(campaign_results)
    rows: list[dict[str, object]] = []
    grouped = campaign_results.groupby(["sampling_method", "stopping_method"], sort=False)
    for (sampling_method, stopping_method), group in grouped:
        rows.append(
            _build_analysis_row(
                group,
                sampling_method=sampling_method,
                stopping_method=stopping_method,
            )
        )
    return pd.DataFrame(rows, columns=COVERAGE_ANALYSIS_COLUMNS)


def write_study_outputs(
    result: EmpiricalCoverageStudyResult,
    config: EmpiricalCoverageStudyConfig,
    *,
    overwrite: bool = False,
) -> EmpiricalCoverageOutputPaths:
    """Write the reference, campaign, and aggregate CSVs under the output directory."""
    config.output_dir.mkdir(parents=True, exist_ok=True)
    output_paths = EmpiricalCoverageOutputPaths(
        reference_results_csv=config.output_dir / REFERENCE_RESULTS_FILENAME,
        campaign_results_csv=config.output_dir / CAMPAIGN_RESULTS_FILENAME,
        coverage_analysis_csv=config.output_dir / COVERAGE_ANALYSIS_FILENAME,
    )
    _ensure_writable(output_paths.reference_results_csv, overwrite=overwrite)
    _ensure_writable(output_paths.campaign_results_csv, overwrite=overwrite)
    _ensure_writable(output_paths.coverage_analysis_csv, overwrite=overwrite)
    result.reference_results.to_csv(output_paths.reference_results_csv, index=False)
    result.campaign_results.to_csv(output_paths.campaign_results_csv, index=False)
    result.coverage_analysis.to_csv(output_paths.coverage_analysis_csv, index=False)
    return output_paths


def _build_procedure(stopping_method: str, config: EmpiricalCoverageStudyConfig) -> Procedure:
    if stopping_method == "fixed_budget":
        return FixedBudgetProcedure(FixedBudgetConfig(config.fixed_budget))
    if stopping_method == "naive_fwci":
        return NaiveFWCIProcedure(
            NaiveFWCIConfig(
                config.n_min, config.batch_size, config.relative_epsilon, config.confidence_level
            )
        )
    if stopping_method == "confirmed_fwci":
        return ConfirmedFWCIProcedure(
            ConfirmedFWCIConfig(
                config.n_min,
                config.batch_size,
                config.relative_epsilon,
                config.confidence_level,
                config.k_confirm,
            )
        )
    return AsapyInspiredProcedure(
        AsapyInspiredConfig(
            config.n_min, config.batch_size, config.asapy_threshold, config.confidence_level
        )
    )


def _final_row(
    result: CampaignResult,
    responses: np.ndarray,
    *,
    sampling_method: str,
    config: EmpiricalCoverageStudyConfig,
) -> dict[str, object]:
    stopping_method = result.config.procedure_id
    if result.status == "completed":
        final_state, stop_reason = FINAL_STATE_STOPPED, result.outcome.stop_reason
    elif result.status == "n_max_reached":
        final_state = stop_reason = FINAL_STATE_N_MAX_REACHED
    else:
        raise ValueError(f"{stopping_method} ended with {result.status}: {result.error}")
    samples_used = result.cost
    evidence = _checkpoint_evidence(responses, samples_used, config)
    confirmations = (
        _trailing_confirmations(responses, samples_used, config)
        if stopping_method == "confirmed_fwci"
        else 0
    )
    return {
        "sampling_method": sampling_method,
        "evaluation_mode": EVALUATION_MODE_OPERATIONAL_STOP,
        "stopping_method": stopping_method,
        "method_role": PUBLISHED_METHOD_ROLES[stopping_method],
        "final_state": final_state,
        "stop_reason": stop_reason,
        "samples_used": samples_used,
        "batches_used": samples_used // config.batch_size,
        "final_mean_estimate": evidence.mean_estimate,
        "ci_lower": evidence.ci_lower,
        "ci_upper": evidence.ci_upper,
        "ci_half_width": evidence.ci_half_width,
        "relative_half_width": evidence.relative_half_width,
        "relative_change": evidence.relative_change,
        "confirmation_count": confirmations,
        "confidence_level": config.confidence_level,
        "relative_epsilon": config.relative_epsilon,
        "asapy_threshold": config.asapy_threshold,
        "n_min": config.n_min,
        "n_max": config.sample_count,
        "k_confirm": config.k_confirm,
    }


def _checkpoint_evidence(
    responses: np.ndarray, sample_count: int, config: EmpiricalCoverageStudyConfig
) -> CheckpointEvidence:
    """Evidence at a batch checkpoint, relative to the previous batch checkpoint."""
    previous = None
    if sample_count > config.batch_size:
        previous = calculate_checkpoint_evidence(
            responses[: sample_count - config.batch_size],
            confidence_level=config.confidence_level,
        )
    return calculate_checkpoint_evidence(
        responses[:sample_count],
        confidence_level=config.confidence_level,
        previous_mean_estimate=None if previous is None else previous.mean_estimate,
        previous_standard_deviation=None if previous is None else previous.standard_deviation,
    )


def _trailing_confirmations(
    responses: np.ndarray, sample_count: int, config: EmpiricalCoverageStudyConfig
) -> int:
    """Consecutive precision hits ending at the final checkpoint, as published."""
    count = 0
    for checkpoint in range(sample_count, 0, -config.batch_size):
        evidence = calculate_checkpoint_evidence(
            responses[:checkpoint], confidence_level=config.confidence_level
        )
        if not fwci_precision_is_reached(
            evidence, n_min=config.n_min, relative_epsilon=config.relative_epsilon
        ):
            break
        count += 1
    return count


def _build_vectorized_sample_results(
    sampling_plan: pd.DataFrame,
    batch_size: int,
) -> pd.DataFrame:
    plan = sampling_plan.reset_index(drop=True)
    altitude_ft = pd.to_numeric(plan["altitude_ft"], errors="raise").to_numpy(dtype=float)
    speed_kt = pd.to_numeric(plan["speed_kt"], errors="raise").to_numpy(dtype=float)
    sample_seeds = pd.to_numeric(plan["seed"], errors="raise").to_numpy(dtype=np.int64)
    wind_component_kt, noise_factor = _sample_stochastic_inputs(sample_seeds)
    lift_drag_ratio = _calculate_lift_drag_ratios(altitude_ft, speed_kt)
    fuel_data = _calculate_route_fuel_arrays(
        speed_kt=speed_kt,
        lift_drag_ratio=lift_drag_ratio,
        wind_component_kt=wind_component_kt,
        noise_factor=noise_factor,
    )

    return pd.DataFrame(
        {
            "sampling_method": plan["sampling_method"].to_numpy(),
            "batch_id": np.arange(len(plan), dtype=np.int64) // batch_size + 1,
            "sample_id": plan["sample_id"].to_numpy(),
            "seed": sample_seeds,
            "altitude_ft": altitude_ft,
            "speed_kt": speed_kt,
            "fuel_consumed": fuel_data["fuel_consumed"],
            "time_of_flight": DEFAULT_ROUTE_DISTANCE_NM / fuel_data["ground_speed_kt"],
            "wind_component_kt": wind_component_kt,
            "noise_factor": noise_factor,
            "base_fuel_consumed": fuel_data["base_fuel_consumed"],
            "ground_speed_kt": fuel_data["ground_speed_kt"],
            "lift_drag_ratio": lift_drag_ratio,
        },
        columns=SAMPLE_RESULT_COLUMNS,
    )


def _sample_stochastic_inputs(sample_seeds: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    wind_config = WindModelConfig()
    noise_config = ResidualNoiseConfig()
    wind_component_kt = np.empty(len(sample_seeds), dtype=float)
    noise_factor = np.empty(len(sample_seeds), dtype=float)

    for index, seed in enumerate(sample_seeds):
        rng = np.random.default_rng(int(seed))
        wind_component_kt[index] = rng.normal(
            loc=wind_config.mean_wind_component_kt,
            scale=wind_config.standard_deviation_wind_component_kt,
        )
        noise_value = rng.normal(loc=0.0, scale=noise_config.sigma_noise)
        noise_factor[index] = np.exp(noise_value - 0.5 * noise_config.sigma_noise**2)

    return wind_component_kt, noise_factor


def _calculate_lift_drag_ratios(altitude_ft: np.ndarray, speed_kt: np.ndarray) -> np.ndarray:
    config = DragPolarConfig()
    density_ratio = np.exp(-altitude_ft / DEFAULT_DENSITY_SCALE_HEIGHT_FT)
    reference_density_ratio = np.exp(
        -DEFAULT_REFERENCE_ALTITUDE_FT / DEFAULT_DENSITY_SCALE_HEIGHT_FT
    )
    lift_coefficient = (
        config.reference_lift_coefficient
        * (reference_density_ratio / density_ratio)
        * (DEFAULT_REFERENCE_SPEED_KT / speed_kt) ** 2
    )
    drag_coefficient = (
        config.zero_lift_drag_coefficient + config.induced_drag_factor * lift_coefficient**2
    )
    return lift_coefficient / drag_coefficient


def _calculate_route_fuel_arrays(
    *,
    speed_kt: np.ndarray,
    lift_drag_ratio: np.ndarray,
    wind_component_kt: np.ndarray,
    noise_factor: np.ndarray,
) -> dict[str, np.ndarray]:
    config = RouteFuelConfig()
    base_fuel_consumed = (
        config.reference_fuel
        * (DEFAULT_ROUTE_DISTANCE_NM / config.reference_distance_nm)
        * (DEFAULT_SYNTHETIC_THRUST_SPECIFIC_FACTOR / config.reference_thrust_specific_factor)
        * (config.reference_speed_kt / speed_kt)
        * (config.reference_lift_drag_ratio / lift_drag_ratio)
    )
    ground_speed_kt = np.maximum(
        speed_kt + wind_component_kt,
        config.minimum_ground_speed_kt,
    )
    wind_factor = speed_kt / ground_speed_kt
    return {
        "base_fuel_consumed": base_fuel_consumed,
        "fuel_consumed": base_fuel_consumed * wind_factor * noise_factor,
        "ground_speed_kt": ground_speed_kt,
    }


def _add_campaign_metadata(
    final_comparison: pd.DataFrame,
    *,
    campaign_id: int,
    campaign_seed: int,
    config: EmpiricalCoverageStudyConfig,
) -> pd.DataFrame:
    result = final_comparison.copy()
    result["campaign_id"] = campaign_id
    result["campaign_seed"] = campaign_seed
    result["planned_sample_count"] = config.sample_count
    result["planned_batch_size"] = config.batch_size
    result["fixed_budget"] = config.fixed_budget
    return result


def _add_reference_metrics(
    campaign_rows: pd.DataFrame,
    reference_truth: ReferenceTruth,
) -> pd.DataFrame:
    result = campaign_rows.copy()
    result["reference_id"] = reference_truth.reference_id
    result["reference_kind"] = reference_truth.reference_kind
    result["reference_sampling_method"] = reference_truth.reference_sampling_method
    result["reference_sample_count"] = reference_truth.reference_sample_count
    result["reference_seed"] = reference_truth.reference_seed
    result["reference_mean_fuel_consumed"] = reference_truth.reference_mean_fuel_consumed
    result["reference_min_fuel_consumed"] = reference_truth.reference_min_fuel_consumed

    final_mean = pd.to_numeric(result["final_mean_estimate"], errors="raise")
    reference_mean = reference_truth.reference_mean_fuel_consumed
    reference_error = final_mean - reference_mean
    reference_absolute_error = reference_error.abs()
    reference_denominator = abs(reference_mean)

    ci_lower = pd.to_numeric(result["ci_lower"], errors="coerce")
    ci_upper = pd.to_numeric(result["ci_upper"], errors="coerce")
    ci_half_width = pd.to_numeric(result["ci_half_width"], errors="coerce")
    relative_half_width = pd.to_numeric(result["relative_half_width"], errors="coerce")
    relative_epsilon = pd.to_numeric(result["relative_epsilon"], errors="raise")

    result["reference_error"] = reference_error
    result["reference_absolute_error"] = reference_absolute_error
    result["reference_relative_error"] = reference_error / reference_denominator
    result["reference_absolute_relative_error"] = reference_absolute_error / reference_denominator
    result["ci_contains_reference_mean"] = (
        (ci_lower <= reference_mean) & (reference_mean <= ci_upper)
    ).fillna(False)
    result["reference_error_within_ci_half_width"] = (
        reference_absolute_error <= ci_half_width
    ).fillna(False)
    result["reference_error_to_ci_half_width_ratio"] = reference_absolute_error / ci_half_width
    result.loc[ci_half_width <= 0, "reference_error_to_ci_half_width_ratio"] = np.nan
    result["ci_width"] = ci_upper - ci_lower
    result["precision_target_met"] = (relative_half_width <= relative_epsilon).fillna(False)
    result["coverage_and_precision_met"] = (
        result["ci_contains_reference_mean"] & result["precision_target_met"]
    )
    return result.loc[:, CAMPAIGN_RESULT_COLUMNS]


def _build_analysis_row(
    group: pd.DataFrame,
    *,
    sampling_method: object,
    stopping_method: object,
) -> dict[str, object]:
    campaign_count = len(group)
    coverage_count = _boolean_count(group["ci_contains_reference_mean"])
    precision_count = _boolean_count(group["precision_target_met"])
    joint_count = _boolean_count(group["coverage_and_precision_met"])
    coverage_rate = coverage_count / campaign_count
    expected_coverage = float(group["confidence_level"].iloc[0])

    reference_error = pd.to_numeric(group["reference_error"], errors="raise")
    reference_absolute_error = pd.to_numeric(group["reference_absolute_error"], errors="raise")
    reference_absolute_relative_error = pd.to_numeric(
        group["reference_absolute_relative_error"],
        errors="raise",
    )
    ci_half_width = pd.to_numeric(group["ci_half_width"], errors="coerce")
    relative_half_width = pd.to_numeric(group["relative_half_width"], errors="coerce")
    samples_used = pd.to_numeric(group["samples_used"], errors="raise")
    batches_used = pd.to_numeric(group["batches_used"], errors="raise")
    n_max_reached_count = int((group["final_state"] == FINAL_STATE_N_MAX_REACHED).sum())

    return {
        "sampling_method": sampling_method,
        "stopping_method": stopping_method,
        "method_role": group["method_role"].iloc[0],
        "reference_sampling_method": group["reference_sampling_method"].iloc[0],
        "reference_sample_count": int(group["reference_sample_count"].iloc[0]),
        "campaign_count": campaign_count,
        "ci_contains_reference_mean_count": coverage_count,
        "ci_contains_reference_mean_rate": coverage_rate,
        "expected_nominal_coverage": expected_coverage,
        "coverage_rate_minus_nominal": coverage_rate - expected_coverage,
        "coverage_rate_standard_error": sqrt(
            coverage_rate * (1.0 - coverage_rate) / campaign_count
        ),
        "precision_target_met_count": precision_count,
        "precision_target_met_rate": precision_count / campaign_count,
        "coverage_and_precision_met_count": joint_count,
        "coverage_and_precision_met_rate": joint_count / campaign_count,
        "mean_reference_error": float(reference_error.mean()),
        "mean_reference_absolute_error": float(reference_absolute_error.mean()),
        "median_reference_absolute_error": float(reference_absolute_error.median()),
        "rmse_reference_error": float(sqrt((reference_error**2).mean())),
        "p95_reference_absolute_error": float(reference_absolute_error.quantile(0.95)),
        "mean_reference_absolute_relative_error": float(reference_absolute_relative_error.mean()),
        "mean_ci_half_width": float(ci_half_width.mean()),
        "median_ci_half_width": float(ci_half_width.median()),
        "mean_relative_half_width": float(relative_half_width.mean()),
        "median_relative_half_width": float(relative_half_width.median()),
        "mean_samples_used": float(samples_used.mean()),
        "median_samples_used": float(samples_used.median()),
        "min_samples_used": int(samples_used.min()),
        "max_samples_used": int(samples_used.max()),
        "mean_batches_used": float(batches_used.mean()),
        "n_max_reached_count": n_max_reached_count,
        "n_max_reached_rate": n_max_reached_count / campaign_count,
    }


def _validate_campaign_results(campaign_results: pd.DataFrame) -> None:
    missing_columns = [
        column for column in CAMPAIGN_RESULT_COLUMNS if column not in campaign_results.columns
    ]
    if missing_columns:
        missing_text = ", ".join(missing_columns)
        raise ValueError(f"campaign_results missing required columns: {missing_text}")
    if campaign_results.empty:
        raise ValueError("campaign_results must not be empty")


def _boolean_count(values: pd.Series) -> int:
    return int(values.astype(bool).sum())


def _ensure_writable(path: Path, *, overwrite: bool) -> None:
    if path.exists() and not overwrite:
        raise FileExistsError(f"{path} already exists; pass --overwrite to replace it")


def _reference_id(*, sampling_method: str, sample_count: int, seed: int) -> str:
    return f"empirical_{sampling_method}_n{sample_count}_seed{seed}"


def _validate_integer(name: str, value: int) -> None:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} must be an integer")


def _validate_positive_integer(name: str, value: int) -> None:
    _validate_integer(name, value)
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


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse local study arguments."""
    parser = argparse.ArgumentParser(
        description="Run the local multi-seed empirical coverage study.",
    )
    parser.add_argument("--campaign-count", type=int, default=DEFAULT_CAMPAIGN_COUNT)
    parser.add_argument(
        "--reference-sample-count",
        type=int,
        default=DEFAULT_REFERENCE_SAMPLE_COUNT,
    )
    parser.add_argument("--sample-count", type=int, default=DEFAULT_SAMPLE_COUNT)
    parser.add_argument("--fixed-budget", type=int, default=DEFAULT_FIXED_BUDGET)
    parser.add_argument("--n-min", type=int, default=DEFAULT_N_MIN)
    parser.add_argument("--batch-size", type=int, default=DEFAULT_BATCH_SIZE)
    parser.add_argument("--campaign-seed-start", type=int, default=DEFAULT_CAMPAIGN_SEED_START)
    parser.add_argument("--reference-seed", type=int, default=DEFAULT_REFERENCE_SEED)
    parser.add_argument("--confidence-level", type=float, default=DEFAULT_CONFIDENCE_LEVEL)
    parser.add_argument("--relative-epsilon", type=float, default=DEFAULT_RELATIVE_EPSILON)
    parser.add_argument("--k-confirm", type=int, default=DEFAULT_K_CONFIRM)
    parser.add_argument("--asapy-threshold", type=float, default=DEFAULT_ASAPY_THRESHOLD)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Replace existing output CSV files when present.",
    )
    return parser.parse_args(argv)


def config_from_args(args: argparse.Namespace) -> EmpiricalCoverageStudyConfig:
    """Build the study configuration from parsed arguments."""
    return EmpiricalCoverageStudyConfig(
        campaign_count=args.campaign_count,
        reference_sample_count=args.reference_sample_count,
        sample_count=args.sample_count,
        fixed_budget=args.fixed_budget,
        n_min=args.n_min,
        batch_size=args.batch_size,
        campaign_seed_start=args.campaign_seed_start,
        reference_seed=args.reference_seed,
        confidence_level=args.confidence_level,
        relative_epsilon=args.relative_epsilon,
        k_confirm=args.k_confirm,
        asapy_threshold=args.asapy_threshold,
        output_dir=args.output_dir,
    )


def main(argv: list[str] | None = None) -> int:
    """Run the local study and write the three evidence CSV outputs."""
    args = parse_args(argv)
    config = config_from_args(args)
    result = build_empirical_coverage_study(config)
    output_paths = write_study_outputs(result, config, overwrite=args.overwrite)

    print("Empirical coverage study completed")
    print(f"Reference ID: {result.reference_truth.reference_id}")
    print(f"Reference rows: {len(result.reference_results)}")
    print(f"Campaign rows: {len(result.campaign_results)}")
    print(f"Coverage rows: {len(result.coverage_analysis)}")
    print(f"Reference results: {output_paths.reference_results_csv}")
    print(f"Campaign results: {output_paths.campaign_results_csv}")
    print(f"Coverage analysis: {output_paths.coverage_analysis_csv}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
