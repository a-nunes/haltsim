"""CLI composition for the simulation study: reference, campaign, evaluation and ASA replay."""

import logging
import shlex
import sys
from argparse import ArgumentParser, ArgumentTypeError, Namespace
from collections.abc import Sequence
from pathlib import Path

from sandbox_aero.study.asa_replay import (
    load_round_results,
    run_round_replay,
    summarize_round_reference,
)
from sandbox_aero.study.campaign_run import (
    StudyTechnicalFailure,
    load_condition_records,
    load_run_config,
    resume_study_run,
    start_study_run,
)
from sandbox_aero.study.config import load_study_config
from sandbox_aero.study.evaluation import evaluate_study, write_evaluation
from sandbox_aero.study.reference import run_condition_reference, set_config_references
from sandbox_aero.study.run_outputs import sha256_file, write_new_json

STUDY_COMMANDS = (
    "study-reference",
    "study-set-reference",
    "study-campaign",
    "study-resume",
    "study-evaluate",
    "study-asa-reference",
    "study-replay",
)
WORKERS_HELP = "Processes for the campaigns of each condition (default: 1, serial). Linux only."


def _worker_count(text: str) -> int:
    value = int(text)
    if value < 1:
        raise ArgumentTypeError("workers must be at least 1")
    return value


def add_study_parsers(subparsers) -> None:
    reference = subparsers.add_parser(
        "study-reference", help="Run the per-condition reference (preliminary, final, extension)."
    )
    reference.add_argument("--config", type=Path, required=True)
    reference.add_argument("--output-dir", type=Path, required=True)
    reference.add_argument("--conditions", nargs="+", help="Subset of condition names.")

    set_reference = subparsers.add_parser(
        "study-set-reference", help="Copy r from a study-reference run into the JSON study config."
    )
    set_reference.add_argument("--config", type=Path, required=True)
    set_reference.add_argument("--reference-dir", type=Path, required=True)

    campaign = subparsers.add_parser(
        "study-campaign", help="Run the paired study campaigns of a JSON study config."
    )
    campaign.add_argument("--config", type=Path, required=True)
    campaign.add_argument("--output-dir", type=Path, required=True)
    campaign.add_argument("--conditions", nargs="+", help="Subset of condition names.")
    campaign.add_argument("--methods", nargs="+", help="Subset of method names.")
    campaign.add_argument("--workers", type=_worker_count, default=1, help=WORKERS_HELP)

    resume = subparsers.add_parser(
        "study-resume", help="Resume an interrupted study run from its snapshot config."
    )
    resume.add_argument("--run-dir", type=Path, required=True)
    resume.add_argument("--workers", type=_worker_count, default=1, help=WORKERS_HELP)

    evaluate = subparsers.add_parser(
        "study-evaluate",
        help="Judge the adequacy requirements, diagnostics, preferences and adequacy "
        "declaration (A5) on campaigns 1..k of a study run.",
    )
    evaluate.add_argument("--run-dir", type=Path, required=True)
    evaluate.add_argument("--output-dir", type=Path, required=True)
    evaluate.add_argument("--campaigns", type=int, help="Prefix size k (default: all).")

    asa_reference = subparsers.add_parser(
        "study-asa-reference", help="Summarize the reference rounds of the ASA into r."
    )
    asa_reference.add_argument("--config", type=Path, required=True)
    asa_reference.add_argument("--results", type=Path, nargs="+", required=True)
    asa_reference.add_argument("--output", type=Path, required=True)

    replay = subparsers.add_parser(
        "study-replay", help="Replay every method over a closed ASA campaign round."
    )
    replay.add_argument("--config", type=Path, required=True)
    replay.add_argument("--results", type=Path, required=True)
    replay.add_argument("--reference-summary", type=Path, required=True)
    replay.add_argument("--output-dir", type=Path, required=True)
    replay.add_argument("--condition", default="nominal")


def run_study_command(args: Namespace, parser: ArgumentParser, argv: Sequence[str]) -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    command = "sandbox-aero " + shlex.join(argv)
    try:
        if args.command == "study-reference":
            return _reference(args, command)
        if args.command == "study-set-reference":
            return _set_reference(args)
        if args.command == "study-asa-reference":
            return _asa_reference(args)
        if args.command == "study-replay":
            return _replay(args, command)
        if args.command == "study-campaign":
            manifest = start_study_run(
                config_path=args.config,
                output_dir=args.output_dir,
                conditions=None if args.conditions is None else tuple(args.conditions),
                methods=None if args.methods is None else tuple(args.methods),
                command=command,
                workers=args.workers,
            )
            return _report_run(manifest, args.output_dir)
        if args.command == "study-resume":
            return _report_run(
                resume_study_run(output_dir=args.run_dir, command=command, workers=args.workers),
                args.run_dir,
            )
        return _evaluate(args, command)
    except StudyTechnicalFailure as error:
        print(f"Technical failure; evidence preserved: {error}", file=sys.stderr)
        return 1
    except (ValueError, OSError) as error:
        parser.error(str(error))


def _reference(args: Namespace, command: str) -> int:
    config = load_study_config(args.config)
    names = args.conditions or [c.name for c in config.conditions]
    args.output_dir.mkdir(parents=True, exist_ok=False)
    (args.output_dir / "config-snapshot.json").write_bytes(args.config.read_bytes())
    for name in names:
        summary = run_condition_reference(
            config=config,
            condition=config.condition(name),
            output_dir=args.output_dir / name,
            command=command,
        )
        met = "met" if summary["precision_target_met"] else "NOT met"
        print(
            f"{name}: r = {summary['mean']!r}; N = {summary['sample_count']}; "
            f"relative half-width {summary['relative_half_width']:.6%} ({met})"
        )
    return 0


def _set_reference(args: Namespace) -> int:
    for name, value in set_config_references(args.config, args.reference_dir).items():
        print(f"{name}: r = {value!r}")
    return 0


def _asa_reference(args: Namespace) -> int:
    summary = summarize_round_reference(
        config=load_study_config(args.config),
        results=[load_round_results(path) for path in args.results],
    )
    write_new_json(args.output, summary)
    met = "met" if summary["precision_target_met"] else "NOT met"
    print(
        f"r = {summary['mean']!r}; N = {summary['sample_count']}; "
        f"planned N = {summary['planned_reference_size_approximation']}; target {met}"
    )
    return 0


def _replay(args: Namespace, command: str) -> int:
    evaluation = run_round_replay(
        config=load_study_config(args.config),
        condition_name=args.condition,
        results_path=args.results,
        reference_path=args.reference_summary,
        output_dir=args.output_dir,
        command=command,
    )
    condition = evaluation["conditions"][0]
    print(f"{condition['condition']}: winners {condition['selection']['winners'] or 'none'}")
    print(f"Round statuses: {evaluation['round']['statuses']}")
    print(f"Summary: {args.output_dir / 'summary.json'}")
    return 0


def _report_run(manifest: dict, run_dir: Path) -> int:
    for name, state in manifest["conditions"].items():
        print(
            f"{name}: {state['completed_campaigns']} campaigns; "
            f"{state['scenario_calls']} scenario calls; {state['elapsed_seconds']:.1f} s"
        )
    print(f"Manifest: {run_dir / 'manifest.json'}")
    return 0


def _evaluate(args: Namespace, command: str) -> int:
    config, manifest = load_run_config(args.run_dir)
    count = args.campaigns or config.campaign_count
    if not 1 <= count <= config.campaign_count:
        raise ValueError(f"--campaigns must be between 1 and {config.campaign_count}")
    records = {
        c.name: load_condition_records(args.run_dir, c.name, count) for c in config.conditions
    }
    evaluation = evaluate_study(config, records)
    write_evaluation(
        evaluation,
        args.output_dir,
        inputs={
            "run_dir": str(args.run_dir),
            "run_manifest_sha256": sha256_file(args.run_dir / "manifest.json"),
            "run_status": manifest["status"],
            "campaign_prefix": count,
            "command": command,
        },
    )
    for condition in evaluation["conditions"]:
        print(f"{condition['condition']}: winners {condition['selection']['winners'] or 'none'}")
    print(f"Summary: {args.output_dir / 'summary.json'}")
    return 0
