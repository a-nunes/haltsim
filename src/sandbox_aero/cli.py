"""Command-line interface for Sandbox Aero."""

from argparse import ArgumentParser, Namespace
from collections.abc import Sequence
from pathlib import Path

import pandas as pd

from sandbox_aero.config import AppConfig
from sandbox_aero.experiments import (
    DEFAULT_BATCH_SIZE,
    DEFAULT_COMPARISON_SEED,
    BatchExecutionConfig,
    build_stopping_comparison,
    execute_sampling_plan_in_batches,
)
from sandbox_aero.sampling import SamplingPlanConfig, SamplingRange, generate_sampling_plan
from sandbox_aero.sampling.plans import (
    DEFAULT_ALTITUDE_RANGE,
    DEFAULT_SPEED_RANGE,
    SUPPORTED_SAMPLING_METHODS,
)
from sandbox_aero.scenarios import RouteScenarioInput, RouteScenarioResult, run_route_scenario
from sandbox_aero.stopping import (
    DEFAULT_ASAPY_THRESHOLD,
    DEFAULT_CONFIDENCE_LEVEL,
    DEFAULT_K_CONFIRM,
    DEFAULT_N_MAX,
    DEFAULT_N_MIN,
    DEFAULT_RELATIVE_EPSILON,
)

SCENARIO_KIND = "reduced synthetic route model bench"
SMOKE_SAFE_LANGUAGE_NOTE = (
    "Note: reduced synthetic route-model metric for a local experimental bench; "
    "not ASA, not real AsaPy, not a high-fidelity aeronautical simulator."
)


def _add_sampling_plan_arguments(parser: ArgumentParser) -> None:
    parser.add_argument(
        "--method",
        choices=tuple(sorted(SUPPORTED_SAMPLING_METHODS)),
        required=True,
        help="Sampling method to use.",
    )
    parser.add_argument(
        "--sample-count",
        type=int,
        required=True,
        help="Number of sample points to generate.",
    )
    parser.add_argument(
        "--seed",
        type=int,
        required=True,
        help="Deterministic campaign seed for plan generation.",
    )
    parser.add_argument(
        "--altitude-min-ft",
        type=float,
        default=DEFAULT_ALTITUDE_RANGE.lower,
        help="Lower altitude bound in feet.",
    )
    parser.add_argument(
        "--altitude-max-ft",
        type=float,
        default=DEFAULT_ALTITUDE_RANGE.upper,
        help="Upper altitude bound in feet.",
    )
    parser.add_argument(
        "--speed-min-kt",
        type=float,
        default=DEFAULT_SPEED_RANGE.lower,
        help="Lower speed bound in knots.",
    )
    parser.add_argument(
        "--speed-max-kt",
        type=float,
        default=DEFAULT_SPEED_RANGE.upper,
        help="Upper speed bound in knots.",
    )


def build_parser() -> ArgumentParser:
    """Build the command-line parser."""
    parser = ArgumentParser(
        prog="sandbox-aero",
        description="Sandbox Aero SIGE 2026 command-line interface.",
    )
    parser.add_argument(
        "--version",
        action="store_true",
        help="Show the Sandbox Aero version and exit.",
    )

    subparsers = parser.add_subparsers(dest="command")
    smoke_parser = subparsers.add_parser(
        "smoke-scenario",
        help="Run one reduced synthetic route-model bench point.",
    )
    default_input = RouteScenarioInput()
    smoke_parser.add_argument(
        "--route-distance-nm",
        type=float,
        default=default_input.route_distance_nm,
        help="Route distance in nautical miles.",
    )
    smoke_parser.add_argument(
        "--altitude-ft",
        type=float,
        default=default_input.altitude_ft,
        help="Altitude in feet.",
    )
    smoke_parser.add_argument(
        "--speed-kt",
        type=float,
        default=default_input.speed_kt,
        help="Speed in knots.",
    )
    smoke_parser.add_argument(
        "--seed",
        type=int,
        default=default_input.seed,
        help="Deterministic seed for reduced route-model variability.",
    )

    preview_parser = subparsers.add_parser(
        "preview-sampling-plan",
        help="Print a reproducible LHS or Monte Carlo sampling plan preview.",
    )
    _add_sampling_plan_arguments(preview_parser)

    batch_parser = subparsers.add_parser(
        "run-batch-execution",
        help="Execute a sampling plan in batches and print in-memory evidence.",
    )
    _add_sampling_plan_arguments(batch_parser)
    batch_parser.add_argument(
        "--batch-size",
        type=int,
        required=True,
        help="Number of sample points to execute per batch.",
    )

    compare_parser = subparsers.add_parser(
        "compare-stopping",
        help="Print the stopping-criteria final comparison table.",
    )
    compare_parser.add_argument(
        "--sample-count",
        type=int,
        default=DEFAULT_N_MAX,
        help="Maximum sample budget for each sampling method.",
    )
    compare_parser.add_argument(
        "--batch-size",
        type=int,
        default=DEFAULT_BATCH_SIZE,
        help="Number of sample points per batch checkpoint.",
    )
    compare_parser.add_argument(
        "--seed",
        type=int,
        default=DEFAULT_COMPARISON_SEED,
        help="Deterministic campaign seed for plan generation.",
    )
    compare_parser.add_argument(
        "--confidence-level",
        type=float,
        default=DEFAULT_CONFIDENCE_LEVEL,
        help="Two-sided confidence level used for FWCI evidence.",
    )
    compare_parser.add_argument(
        "--relative-epsilon",
        type=float,
        default=DEFAULT_RELATIVE_EPSILON,
        help="Relative half-width threshold for FWCI criteria.",
    )
    compare_parser.add_argument(
        "--n-min",
        type=int,
        default=DEFAULT_N_MIN,
        help="Minimum sample count before adaptive stopping can be eligible.",
    )
    compare_parser.add_argument(
        "--k-confirm",
        type=int,
        default=DEFAULT_K_CONFIRM,
        help="Consecutive FWCI confirmations required by confirmed FWCI.",
    )
    compare_parser.add_argument(
        "--asapy-threshold",
        type=float,
        default=DEFAULT_ASAPY_THRESHOLD,
        help="Relative-change threshold for the AsaPy-inspired heuristic.",
    )
    compare_parser.add_argument(
        "--fixed-budget",
        type=int,
        default=None,
        help="Optional fixed-budget stopping sample count; defaults to sample-count.",
    )
    compare_parser.add_argument(
        "--output-csv",
        type=Path,
        default=None,
        help="Optional path for writing only the final comparison table as CSV.",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command-line interface."""
    config = AppConfig()
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.version:
        print(f"{config.name} {config.version}")
        return 0

    if args.command == "smoke-scenario":
        return _run_smoke_scenario(args, parser)

    if args.command == "preview-sampling-plan":
        return _run_preview_sampling_plan(args, parser)

    if args.command == "run-batch-execution":
        return _run_batch_execution(args, parser)

    if args.command == "compare-stopping":
        return _run_compare_stopping(args, parser)

    print("Sandbox Aero inicializado. Comandos experimentais serão adicionados na v1.")
    print(f"Outputs esperados em: {config.paths.outputs_dir}")
    return 0


def _run_smoke_scenario(args: Namespace, parser: ArgumentParser) -> int:
    try:
        scenario_input = RouteScenarioInput(
            route_distance_nm=args.route_distance_nm,
            altitude_ft=args.altitude_ft,
            speed_kt=args.speed_kt,
            seed=args.seed,
        )
        result = run_route_scenario(scenario_input)
    except ValueError as error:
        parser.error(str(error))

    _print_smoke_scenario_result(result)
    return 0


def _run_preview_sampling_plan(args: Namespace, parser: ArgumentParser) -> int:
    try:
        plan = _generate_sampling_plan_from_args(args)
    except ValueError as error:
        parser.error(str(error))

    print(plan.to_string(index=False))
    return 0


def _run_batch_execution(args: Namespace, parser: ArgumentParser) -> int:
    try:
        plan = _generate_sampling_plan_from_args(args)
        evidence = execute_sampling_plan_in_batches(
            plan,
            BatchExecutionConfig(batch_size=args.batch_size),
        )
    except ValueError as error:
        parser.error(str(error))

    print("Sample results")
    print(evidence.sample_results.to_string(index=False))
    print()
    print("Batch progress")
    print(evidence.batch_progress.to_string(index=False))
    return 0


def _run_compare_stopping(args: Namespace, parser: ArgumentParser) -> int:
    try:
        result = build_stopping_comparison(
            sample_count=args.sample_count,
            batch_size=args.batch_size,
            seed=args.seed,
            confidence_level=args.confidence_level,
            relative_epsilon=args.relative_epsilon,
            n_min=args.n_min,
            k_confirm=args.k_confirm,
            asapy_threshold=args.asapy_threshold,
            fixed_budget=args.fixed_budget,
        )
    except ValueError as error:
        parser.error(str(error))

    final_comparison = result.final_comparison
    print(final_comparison.to_string(index=False))
    if args.output_csv is not None:
        final_comparison.to_csv(args.output_csv, index=False)
    return 0


def _generate_sampling_plan_from_args(args: Namespace) -> pd.DataFrame:
    config = SamplingPlanConfig(
        sampling_method=args.method,
        sample_count=args.sample_count,
        seed=args.seed,
        altitude_range=SamplingRange(args.altitude_min_ft, args.altitude_max_ft),
        speed_range=SamplingRange(args.speed_min_kt, args.speed_max_kt),
    )
    return generate_sampling_plan(config)


def _print_smoke_scenario_result(result: RouteScenarioResult) -> None:
    scenario_input = result.scenario_input

    print("Sandbox Aero reduced route-model smoke: SUCCESS")
    print()
    print("Scenario:")
    print(f"  label: {scenario_input.scenario_label}")
    print(f"  kind: {SCENARIO_KIND}")
    print()
    print("Inputs:")
    print(f"  route_distance_nm: {scenario_input.route_distance_nm}")
    print(f"  altitude_ft: {scenario_input.altitude_ft}")
    print(f"  speed_kt: {scenario_input.speed_kt}")
    print(f"  seed: {scenario_input.seed}")
    print()
    print("Outputs:")
    print(f"  fuel_consumed: {result.fuel_consumed:.3f} synthetic_units")
    print(f"  time_of_flight_hours: {result.time_of_flight_hours:.3f}")
    print()
    print("Diagnostics:")
    print(f"  wind_component_kt: {result.wind_component_kt:.3f}")
    print(f"  noise_factor: {result.noise_factor:.6f}")
    print(f"  ground_speed_kt: {result.ground_speed_kt:.3f}")
    print(f"  lift_drag_ratio: {result.lift_drag_ratio:.3f}")
    print()
    print(SMOKE_SAFE_LANGUAGE_NOTE)


if __name__ == "__main__":
    raise SystemExit(main())
