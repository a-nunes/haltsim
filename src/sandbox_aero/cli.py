"""Command-line interface for Sandbox Aero."""

import sys
from argparse import ArgumentParser, Namespace
from collections.abc import Sequence
from pathlib import Path

from sandbox_aero import __version__
from sandbox_aero.online_cli import add_online_parser, run_online_command
from sandbox_aero.sampling import SamplingPlanConfig, SamplingRange
from sandbox_aero.sampling.campaign_plans import (
    CampaignPlansConfig,
    load_campaign_plan,
    write_campaign_plans,
)
from sandbox_aero.sampling.plans import (
    DEFAULT_ALTITUDE_RANGE,
    DEFAULT_SPEED_RANGE,
    SUPPORTED_SAMPLING_METHODS,
)
from sandbox_aero.study_cli import STUDY_COMMANDS, add_study_parsers, run_study_command

PROJECT_NAME = "sandbox-aero"


def build_parser() -> ArgumentParser:
    """Build the command-line parser."""
    parser = ArgumentParser(prog=PROJECT_NAME, description="Sandbox Aero (HaltSim) bench.")
    parser.add_argument(
        "--version", action="store_true", help="Show the Sandbox Aero version and exit."
    )
    subparsers = parser.add_subparsers(dest="command")
    add_online_parser(subparsers)
    add_study_parsers(subparsers)

    plans_parser = subparsers.add_parser(
        "generate-campaign-plans",
        help="Save one input CSV per campaign, without running simulations.",
    )
    plans_parser.add_argument(
        "--method", choices=tuple(sorted(SUPPORTED_SAMPLING_METHODS)), required=True
    )
    plans_parser.add_argument("--sample-count", type=int, required=True)
    plans_parser.add_argument("--seed", type=int, required=True)
    plans_parser.add_argument("--altitude-min-ft", type=float, default=DEFAULT_ALTITUDE_RANGE.lower)
    plans_parser.add_argument("--altitude-max-ft", type=float, default=DEFAULT_ALTITUDE_RANGE.upper)
    plans_parser.add_argument("--speed-min-kt", type=float, default=DEFAULT_SPEED_RANGE.lower)
    plans_parser.add_argument("--speed-max-kt", type=float, default=DEFAULT_SPEED_RANGE.upper)
    plans_parser.add_argument("--campaign-count", type=int, required=True)
    plans_parser.add_argument("--output-dir", type=Path, required=True)

    inspect_parser = subparsers.add_parser(
        "inspect-campaign-plan",
        help="Load and validate a saved campaign CSV without regenerating inputs.",
    )
    inspect_parser.add_argument("--input-csv", type=Path, required=True)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command-line interface."""
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.version:
        print(f"{PROJECT_NAME} {__version__}")
        return 0
    if args.command == "run-online-campaign":
        return run_online_command(args, parser)
    if args.command in STUDY_COMMANDS:
        return run_study_command(args, parser, sys.argv[1:] if argv is None else argv)
    if args.command == "generate-campaign-plans":
        return _run_generate_campaign_plans(args, parser)
    if args.command == "inspect-campaign-plan":
        return _run_inspect_campaign_plan(args, parser)
    parser.print_help()
    return 0


def _run_generate_campaign_plans(args: Namespace, parser: ArgumentParser) -> int:
    try:
        plan_config = SamplingPlanConfig(
            sampling_method=args.method,
            sample_count=args.sample_count,
            seed=args.seed,
            altitude_range=SamplingRange(args.altitude_min_ft, args.altitude_max_ft),
            speed_range=SamplingRange(args.speed_min_kt, args.speed_max_kt),
        )
        paths = write_campaign_plans(
            CampaignPlansConfig(args.campaign_count, plan_config), args.output_dir
        )
    except (ValueError, OSError) as error:
        parser.error(str(error))
    print(f"Saved {len(paths)} campaign plans to {args.output_dir}")
    print(f"Samples per plan: {args.sample_count}; simulations executed: 0")
    print(f"Manifest: {args.output_dir / 'manifest.json'}")
    return 0


def _run_inspect_campaign_plan(args: Namespace, parser: ArgumentParser) -> int:
    try:
        plan = load_campaign_plan(args.input_csv)
    except (ValueError, OSError) as error:
        parser.error(str(error))
    print(f"Campaign: {plan['campaign_id'].iloc[0]}; seed: {plan['campaign_seed'].iloc[0]}")
    print(f"Samples: {len(plan)}; simulations executed: 0")
    print(plan.head().to_string(index=False))
    return 0
