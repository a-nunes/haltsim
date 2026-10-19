"""CLI composition for persisted campaign inputs and independent online procedures."""

import hashlib
from argparse import ArgumentParser, Namespace
from dataclasses import asdict
from pathlib import Path

from sandbox_aero.experiments.campaign_runner import CampaignConfig, run_campaign
from sandbox_aero.reporting.campaign_results import CampaignProvenance, write_campaign_result
from sandbox_aero.sampling.campaign_source import load_route_campaign_source
from sandbox_aero.scenarios.route_execution import execute_route_sample
from sandbox_aero.stopping.asapy_inspired_procedure import (
    AsapyInspiredConfig,
    AsapyInspiredProcedure,
)
from sandbox_aero.stopping.chow_robbins_procedure import ChowRobbinsConfig, ChowRobbinsProcedure
from sandbox_aero.stopping.confirmed_fwci_procedure import (
    ConfirmedFWCIConfig,
    ConfirmedFWCIProcedure,
)
from sandbox_aero.stopping.fixed_budget_procedure import FixedBudgetConfig, FixedBudgetProcedure
from sandbox_aero.stopping.grouped_contrast_procedure import (
    GroupedContrastConfig,
    GroupedContrastProcedure,
)
from sandbox_aero.stopping.grouped_variance_procedure import (
    GroupedVarianceConfig,
    GroupedVarianceProcedure,
)
from sandbox_aero.stopping.hu_double_sequential_procedure import (
    HuDoubleSequentialConfig,
    HuDoubleSequentialProcedure,
)
from sandbox_aero.stopping.hu_multistage_procedure import HuMultistageConfig, HuMultistageProcedure
from sandbox_aero.stopping.naive_fwci_procedure import NaiveFWCIConfig, NaiveFWCIProcedure
from sandbox_aero.stopping.relative_magnitude_procedure import (
    RelativeMagnitudeConfig,
    RelativeMagnitudeProcedure,
)
from sandbox_aero.stopping.steland_chang_procedure import StelandChangConfig, StelandChangProcedure
from sandbox_aero.stopping.sts_relative_procedure import STSRelativeConfig, STSRelativeProcedure


def add_online_parser(subparsers) -> None:
    parser = subparsers.add_parser(
        "run-online-campaign", help="Execute a saved campaign plan CSV online."
    )
    parser.add_argument("--input-csv", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument(
        "--procedure",
        choices=(
            "naive_fwci",
            "confirmed_fwci",
            "asapy_relative_change",
            "fixed_budget",
            "chow_robbins",
            "steland_chang",
            "hu_multistage",
            "hu_double_sequential",
            "grouped_contrast",
            "grouped_variance",
            "relative_magnitude",
            "sts_relative",
        ),
        required=True,
    )
    parser.add_argument("--pilot-size", type=int, help="Pilot for Chow-Robbins or Hu multistage.")
    parser.add_argument(
        "--group-size", type=int, help="Complete group size for grouped procedures."
    )
    parser.add_argument(
        "--pilot-groups", type=int, help="Initial group count for grouped contrasts."
    )
    parser.add_argument("--rho", type=float, help="Acceleration proportion for Hu multistage.")
    parser.add_argument(
        "--minimum-initial-size", type=int, help="Steland-Chang principal minimum, >= 2."
    )
    parser.add_argument(
        "--absolute-half-width",
        type=float,
        help="Fixed absolute d for Chow-Robbins or Steland-Chang.",
    )
    parser.add_argument("--n-max", type=int, required=True)
    parser.add_argument("--n-min", type=int, default=50)
    parser.add_argument("--batch-size", type=int, default=5)
    parser.add_argument("--relative-epsilon", type=float, default=0.02)
    parser.add_argument("--relative-width", type=float, help="C01 full relative width epsilon.")
    parser.add_argument("--beta", type=float, help="C02 initial threshold exponent.")
    parser.add_argument("--confidence-level", type=float, default=0.95)
    parser.add_argument("--k-confirm", type=int, default=2)
    parser.add_argument("--asapy-threshold", type=float, default=0.02)
    parser.add_argument("--fixed-budget", type=int)
    parser.add_argument(
        "--code-revision", required=True, help="Code revision/run label, including dirty state."
    )


def run_online_command(args: Namespace, parser: ArgumentParser) -> int:
    try:
        if args.output_dir.exists():
            raise FileExistsError(f"output directory already exists: {args.output_dir}")
        source_hash = hashlib.sha256(args.input_csv.read_bytes()).hexdigest()
        source = load_route_campaign_source(args.input_csv)
        first = load_route_campaign_source(args.input_csv).take(1)[0]
        if args.procedure == "naive_fwci":
            settings = NaiveFWCIConfig(
                args.n_min, args.batch_size, args.relative_epsilon, args.confidence_level
            )
            procedure = NaiveFWCIProcedure(settings)
        elif args.procedure == "confirmed_fwci":
            settings = ConfirmedFWCIConfig(
                args.n_min,
                args.batch_size,
                args.relative_epsilon,
                args.confidence_level,
                args.k_confirm,
            )
            procedure = ConfirmedFWCIProcedure(settings)
        elif args.procedure == "asapy_relative_change":
            settings = AsapyInspiredConfig(
                args.n_min, args.batch_size, args.asapy_threshold, args.confidence_level
            )
            procedure = AsapyInspiredProcedure(settings)
        elif args.procedure == "sts_relative":
            if args.beta is None:
                raise ValueError("sts_relative requires --beta")
            settings = STSRelativeConfig(
                args.relative_epsilon, args.beta, confidence_level=args.confidence_level
            )
            procedure = STSRelativeProcedure(settings)
        elif args.procedure == "relative_magnitude":
            if args.relative_width is None:
                raise ValueError("relative_magnitude requires --relative-width (full width)")
            settings = RelativeMagnitudeConfig(
                args.n_min, args.batch_size, args.relative_width, args.confidence_level
            )
            procedure = RelativeMagnitudeProcedure(settings)
        elif args.procedure == "chow_robbins":
            if args.pilot_size is None or args.absolute_half_width is None:
                raise ValueError("chow_robbins requires --pilot-size and --absolute-half-width")
            settings = ChowRobbinsConfig(
                args.pilot_size, args.absolute_half_width, args.confidence_level
            )
            procedure = ChowRobbinsProcedure(settings)
        elif args.procedure == "steland_chang":
            if args.minimum_initial_size is None or args.absolute_half_width is None:
                raise ValueError(
                    "steland_chang requires --minimum-initial-size and --absolute-half-width"
                )
            settings = StelandChangConfig(
                args.minimum_initial_size, args.absolute_half_width, args.confidence_level
            )
            procedure = StelandChangProcedure(settings)
        elif args.procedure == "hu_multistage":
            if any(
                value is None
                for value in (args.pilot_size, args.group_size, args.rho, args.absolute_half_width)
            ):
                raise ValueError(
                    "hu_multistage requires pilot-size, group-size, rho and absolute-half-width"
                )
            settings = HuMultistageConfig(
                args.pilot_size,
                args.group_size,
                args.rho,
                args.absolute_half_width,
                args.confidence_level,
            )
            procedure = HuMultistageProcedure(settings)
        elif args.procedure == "hu_double_sequential":
            if any(
                value is None
                for value in (args.pilot_size, args.group_size, args.rho, args.absolute_half_width)
            ):
                raise ValueError(
                    "hu_double_sequential requires pilot-size, group-size, rho "
                    "and absolute-half-width"
                )
            settings = HuDoubleSequentialConfig(
                args.pilot_size,
                args.group_size,
                args.rho,
                args.absolute_half_width,
                args.confidence_level,
            )
            procedure = HuDoubleSequentialProcedure(settings)
        elif args.procedure == "grouped_contrast":
            if any(
                value is None
                for value in (args.pilot_groups, args.group_size, args.absolute_half_width)
            ):
                raise ValueError(
                    "grouped_contrast requires pilot-groups, group-size and absolute-half-width"
                )
            settings = GroupedContrastConfig(
                args.pilot_groups, args.group_size, args.absolute_half_width, args.confidence_level
            )
            procedure = GroupedContrastProcedure(settings)
        elif args.procedure == "grouped_variance":
            if any(
                value is None
                for value in (args.pilot_groups, args.group_size, args.absolute_half_width)
            ):
                raise ValueError(
                    "grouped_variance requires pilot-groups, group-size and absolute-half-width"
                )
            settings = GroupedVarianceConfig(
                args.pilot_groups, args.group_size, args.absolute_half_width, args.confidence_level
            )
            procedure = GroupedVarianceProcedure(settings)
        else:
            settings = FixedBudgetConfig(
                args.fixed_budget if args.fixed_budget is not None else args.n_max
            )
            if settings.sample_count > args.n_max:
                raise ValueError("fixed-budget must not exceed n-max")
            procedure = FixedBudgetProcedure(settings)
        config = CampaignConfig(
            first.campaign_id,
            first.campaign_seed,
            "synthetic-route-model-v1",
            args.procedure,
            args.n_max,
        )
        resolved_settings = asdict(settings)
        if isinstance(settings, HuMultistageConfig):
            resolved_settings["epsilon"] = settings.epsilon
        if isinstance(settings, STSRelativeConfig):
            resolved_settings["first_checkpoint"] = settings.first_checkpoint
            resolved_settings["calibration_source"] = "Dong-Glynn 2019 Table 1 / section 5.1"
        provenance = CampaignProvenance(
            str(args.input_csv),
            source_hash,
            args.code_revision,
            "synthetic-route-model-v1",
            "online-v1",
            resolved_settings,
        )
        result = run_campaign(
            config, source=source, executor=execute_route_sample, procedure=procedure
        )
        write_campaign_result(result, args.output_dir, provenance=provenance)
    except (ValueError, OSError) as error:
        parser.error(str(error))
    print(f"Status: {result.status}; executed: {result.cost}; attempted: {result.attempted}")
    print(f"Manifest: {args.output_dir / 'manifest.json'}")
    return 1 if result.status == "failed" else 0
