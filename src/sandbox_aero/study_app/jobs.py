"""Process adapter: run an argument list in a separate process, with its log in a file.

A job survives a screen reload and a restart of the app. Its record (``<nome>.job.json``)
keeps the arguments, the process id and the log path, and a shell wrapper writes the exit
code to ``<nome>.exit`` when the command ends. The adapter runs what it receives: the core
builds the commands, and this module does not import it (context §2.3).
"""

import json
import os
import subprocess
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

# Atomic exit-code file, written after the command even when the app is gone.
_WRAPPER = 'f=$1; shift; "$@"; code=$?; echo "$code" > "$f.tmp" && mv "$f.tmp" "$f"'
TAIL_LINES = 20


class InvalidJobName(ValueError):
    """A job name that is not a plain file name; the screen states it in its language."""


@dataclass(frozen=True)
class JobStatus:
    """``exit_code`` is ``None`` while running, or when the process ended without one."""

    running: bool
    exit_code: int | None
    log_tail: tuple[str, ...]


def start_job(args: Sequence[str], *, jobs_dir: Path, name: str) -> Path:
    """Start ``args`` in a new session (stdout and stderr in ``<name>.log``); return the log.

    A used job name is refused: the log is created exclusively before the process starts.
    """
    if not name or name in {".", ".."} or Path(name).name != name:
        raise InvalidJobName(f"invalid job name: {name!r}; use a plain name, without a slash")
    jobs_dir.mkdir(parents=True, exist_ok=True)
    log = jobs_dir / f"{name}.log"
    with log.open("xb") as stream:
        process = subprocess.Popen(
            ["sh", "-c", _WRAPPER, "sh", str(_exit_file(jobs_dir, name)), *args],
            stdin=subprocess.DEVNULL,
            stdout=stream,
            stderr=subprocess.STDOUT,
            start_new_session=True,  # a Ctrl-C on the app does not stop the run
        )
    record = {"args": list(args), "pid": process.pid, "log": str(log)}
    with _record(jobs_dir, name).open("x", encoding="utf-8") as stream:
        json.dump(record, stream, indent=2)
    return log


def job_status(jobs_dir: Path, name: str, *, tail_lines: int = TAIL_LINES) -> JobStatus:
    record = json.loads(_record(jobs_dir, name).read_text(encoding="utf-8"))
    running = _alive(record["pid"])
    lines = Path(record["log"]).read_text(encoding="utf-8", errors="replace").splitlines()
    tail = tuple(lines[-tail_lines:])
    exit_file = _exit_file(jobs_dir, name)  # read after the liveness check: no lost exit code
    if exit_file.exists():
        return JobStatus(False, int(exit_file.read_text()), tail)
    return JobStatus(running, None, tail)


def job_names(jobs_dir: Path) -> tuple[str, ...]:
    """Jobs recorded in ``jobs_dir``, so a reloaded screen finds them again."""
    return tuple(sorted(p.name.removesuffix(".job.json") for p in jobs_dir.glob("*.job.json")))


def _alive(pid: int) -> bool:
    try:
        reaped, _ = os.waitpid(pid, os.WNOHANG)  # our child: reap it, so no zombie looks alive
        return reaped == 0
    except ChildProcessError:
        pass  # started by an earlier app process: ask the kernel
    # shortcut: a reused pid of a dead job reads as running; add a start time if that bites.
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def _record(jobs_dir: Path, name: str) -> Path:
    return jobs_dir / f"{name}.job.json"


def _exit_file(jobs_dir: Path, name: str) -> Path:
    return jobs_dir / f"{name}.exit"
