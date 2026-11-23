import subprocess
import sys
import time

import pytest

from sandbox_aero.study_app.jobs import InvalidJobName, JobStatus, job_status, start_job


def _wait(jobs_dir, name, timeout=30.0):
    deadline = time.monotonic() + timeout
    while (status := job_status(jobs_dir, name)).running:
        assert time.monotonic() < deadline, status.log_tail
        time.sleep(0.05)
    return status


def test_a_failed_command_reports_exit_code_3_and_the_last_log_lines(tmp_path):
    code = (
        "import sys\nprint('linha 1', flush=True)\nprint('linha 2', file=sys.stderr)\nsys.exit(3)"
    )
    log = start_job([sys.executable, "-c", code], jobs_dir=tmp_path, name="falha")
    assert _wait(tmp_path, "falha") == JobStatus(False, 3, ("linha 1", "linha 2"))
    assert job_status(tmp_path, "falha", tail_lines=1).log_tail == ("linha 2",)
    assert log.read_text().splitlines() == ["linha 1", "linha 2"]


def test_a_running_job_is_found_by_a_restarted_app_and_then_finishes(tmp_path):
    jobs, gate = tmp_path / "logs", tmp_path / "go"
    code = "import pathlib, sys, time\nwhile not pathlib.Path(sys.argv[1]).exists(): time.sleep(.1)"
    args = [sys.executable, "-c", code + "\nprint('fim')", str(gate)]
    start_job(args, jobs_dir=jobs, name="espera")
    assert job_status(jobs, "espera").running
    # A restarted app is another process: it is not the parent of the job.
    probe = (
        "import sys; from pathlib import Path; from sandbox_aero.study_app.jobs import "
        "job_names, job_status; d = Path(sys.argv[1]); print(job_names(d), "
        "job_status(d, 'espera').running)"
    )
    seen = subprocess.run(
        [sys.executable, "-c", probe, str(jobs)], capture_output=True, text=True, check=True
    )
    assert seen.stdout.strip() == "('espera',) True"
    gate.touch()
    assert _wait(jobs, "espera") == JobStatus(False, 0, ("fim",))
    with pytest.raises(FileExistsError):
        start_job(["true"], jobs_dir=jobs, name="espera")
    with pytest.raises(InvalidJobName, match="without a slash"):
        start_job(["true"], jobs_dir=jobs, name="../fora")
