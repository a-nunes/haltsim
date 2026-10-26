"""Output adapter: exclusive JSON/CSV writes, hashes and code provenance of a study run."""

import csv
import hashlib
import json
import subprocess
import sys
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np

PACKAGE_ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = PACKAGE_ROOT.parents[1]  # src/sandbox_aero -> repository root


def utc_now() -> str:
    return datetime.now(UTC).isoformat()


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def to_json(value: Any) -> str:
    return json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n"


def write_new_text(path: Path, text: str) -> Path:
    """Refuse to overwrite: every artifact is written once."""
    with path.open("x", encoding="utf-8") as stream:
        stream.write(text)
    return path


def write_new_json(path: Path, value: Any) -> Path:
    return write_new_text(path, to_json(value))


def replace_json(path: Path, value: Any) -> Path:
    """Atomic update for living files (run manifest, campaign record)."""
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(to_json(value), encoding="utf-8")
    temporary.replace(path)
    return path


def write_new_csv(path: Path, rows: Sequence[Mapping[str, Any]]) -> Path:
    if not rows:
        raise ValueError("refusing to write an empty CSV")
    with path.open("x", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    return path


def artifact_hashes(directory: Path, names: Sequence[str]) -> dict[str, str]:
    return {name: sha256_file(directory / name) for name in names}


def code_provenance() -> dict[str, Any]:
    """Git revision and state of the package checkout; source hashes of the package."""
    sources = sorted(PACKAGE_ROOT.rglob("*.py"))
    return {
        "revision": _strip(_git("rev-parse", "HEAD")),
        "status_porcelain": _strip(_git("status", "--porcelain")),
        "source_sha256": {
            str(path.relative_to(PACKAGE_ROOT.parent)): sha256_file(path) for path in sources
        },
        "python": sys.version,
        "numpy": np.__version__,
    }


def working_tree_patch() -> bytes:
    patch = _git("diff", "--binary")
    return b"" if patch is None else patch.encode()


def _git(*args: str) -> str | None:
    try:
        return subprocess.run(
            ["git", *args], cwd=PACKAGE_ROOT, capture_output=True, text=True, check=True
        ).stdout
    except (OSError, subprocess.CalledProcessError):
        return None


def _strip(value: str | None) -> str | None:
    return None if value is None else value.strip()
