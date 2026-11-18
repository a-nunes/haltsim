"""The work folder of the studies: its studies, their last change, the recent study and names.

A work folder holds one study per subfolder (``<work folder>/<name>/estudo.json``). It also
keeps a small record of the study a person opened last, and the place (a screen key)
where that person was. The record only helps a person resume: a missing or damaged record
is the same as no record, and a failed write loses nothing of a study.
"""

import json
import logging
import re
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from sandbox_aero.study.protocol_freeze import APPROVALS_FILE
from sandbox_aero.study.protocol_registry import REGISTRY_FILE, load_registry, study_folders_in
from sandbox_aero.study.run_outputs import replace_json

RECENT_FILE = "ultimo-estudo.json"  # record of the last open study, in the work folder
# A study name is a folder name: ASCII letters, digits, hyphen and underscore; no dot, no
# slash and no space, so it never leaves the work folder or hides the folder.
SAFE_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*")
MAX_NAME_LENGTH = 80
NAME_EMPTY, NAME_UNSAFE, NAME_TAKEN = "empty", "unsafe", "taken"
LOGGER = logging.getLogger(__name__)


@dataclass(frozen=True)
class RecentStudy:
    folder: Path
    place: str | None  # screen key where the person was; None when unknown


def last_changed(folder: Path) -> datetime:
    """Latest change of a study: its folder, its registry, its approvals and first subfolders.

    A run adds a folder inside a first-level subfolder (``rodadas/``), which changes the
    time of that subfolder; deeper files do not count.
    """
    paths = [folder, folder / REGISTRY_FILE, folder / APPROVALS_FILE]
    paths += [path for path in folder.iterdir() if path.is_dir()] if folder.is_dir() else []
    times = [path.stat().st_mtime for path in paths if path.exists()]
    return datetime.fromtimestamp(max(times)) if times else datetime.fromtimestamp(0)


def readable(folder: Path) -> bool:
    """Whether the registry of ``folder`` exists and loads with the current schema."""
    return _loads(folder / REGISTRY_FILE)


def most_recent_study(work_folder: Path) -> Path | None:
    """The readable study of ``work_folder`` with the latest change; None if there is none."""
    studies = [folder for folder in study_folders_in(work_folder) if readable(folder)]
    return max(studies, key=last_changed, default=None)


def record_recent(work_folder: Path, folder: Path, place: str | None) -> None:
    """Record ``folder`` and ``place`` as the last open study; a failed write is only logged."""
    record = {"study": str(folder.expanduser().absolute()), "place": place}
    try:
        work_folder.mkdir(parents=True, exist_ok=True)
        replace_json(work_folder / RECENT_FILE, record)
    except OSError as error:
        LOGGER.warning("recent study record not written in %s: %r", work_folder, error)


def recent_study(work_folder: Path) -> RecentStudy | None:
    """The recorded last open study; None if the record is missing, damaged or stale.

    A record is stale when its folder no longer holds a readable registry.
    """
    try:
        record = json.loads((work_folder / RECENT_FILE).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(record, dict) or not isinstance(record.get("study"), str):
        return None
    folder = Path(record["study"])
    if not readable(folder):
        return None
    place = record.get("place")
    return RecentStudy(folder, place if isinstance(place, str) else None)


def study_name_problem(work_folder: Path, name: str) -> str | None:
    """Why ``name`` cannot be a new study in ``work_folder``; None when it can.

    The answer is ``NAME_EMPTY``, ``NAME_UNSAFE`` (characters outside ``SAFE_NAME`` or a
    name longer than ``MAX_NAME_LENGTH``) or ``NAME_TAKEN`` (the folder exists).
    """
    if not name.strip():
        return NAME_EMPTY
    if len(name) > MAX_NAME_LENGTH or not SAFE_NAME.fullmatch(name):
        return NAME_UNSAFE
    if (work_folder / name).exists():
        return NAME_TAKEN
    return None


def examples_in(folder: Path) -> tuple[Path, ...]:
    """Registry files of ``folder`` (``*.json``) that load with the current schema, by name."""
    if not folder.is_dir():
        return ()
    return tuple(path for path in sorted(folder.glob("*.json")) if _loads(path))


def _loads(path: Path) -> bool:
    try:
        load_registry(path)
    except (OSError, ValueError):
        return False
    return True
