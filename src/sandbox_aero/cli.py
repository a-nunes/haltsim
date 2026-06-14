"""Command-line interface for Sandbox Aero."""

from argparse import ArgumentParser
from collections.abc import Sequence

from sandbox_aero.config import AppConfig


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
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command-line interface."""
    config = AppConfig()
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.version:
        print(f"{config.name} {config.version}")
        return 0

    print("Sandbox Aero inicializado. Comandos experimentais serão adicionados na v1.")
    print(f"Outputs esperados em: {config.paths.outputs_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
