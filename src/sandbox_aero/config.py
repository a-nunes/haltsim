"""Configuration objects for the Sandbox Aero project."""

from dataclasses import dataclass, field
from pathlib import Path

from sandbox_aero import __version__

PROJECT_NAME = "sandbox-aero"


@dataclass(frozen=True)
class PathsConfig:
    """Filesystem locations used by project orchestration code."""

    outputs_dir: Path = Path("outputs")


@dataclass(frozen=True)
class AppConfig:
    """Application-level configuration for the initial CLI."""

    name: str = PROJECT_NAME
    version: str = __version__
    paths: PathsConfig = field(default_factory=PathsConfig)
