"""Pilot and main campaign screen: pilot run, main campaign and resume (v1.0, Etapa 4).

Every run uses the frozen ``a3-config.json`` only. The core builds the ``study-*``
commands and reads the run manifests; the process adapter runs the commands. The state
of each run comes from the files (job record, log and manifest), so it survives a reload.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

import streamlit as st

from sandbox_aero.study.protocol_freeze import frozen_manifests
from sandbox_aero.study.protocol_runs import (
    PILOT_PREFIX,
    FrozenA3,
    RunState,
    StudyFolders,
    campaign_command,
    completed_main_runs,
    frozen_a3,
    pilot_command,
    refuse_changed_registry,
    resume_command,
    run_state,
)
from sandbox_aero.study_app import forms, freeze_screen, help_links, jobs, navigation, study_session
from sandbox_aero.study_app.formatting import number as number_text
from sandbox_aero.study_app.formatting import study_path
from sandbox_aero.study_app.i18n import t
from sandbox_aero.study_app.page_style import confirmation_row, irreversible_block
from sandbox_aero.study_app.substeps import SubStep

KEY = "campaign"
SECTION = "a3"
# Job names in the study logs: rodada-<pasta>, retomada-<pasta>-<k>, avaliacao-<nome>.
RUN_JOB, RESUME_JOB, EVALUATION_JOB = "rodada-", "retomada-", "avaliacao-"
POLL_SECONDS = 2.0
PILOT_CAMPAIGNS = 3
RUNNING, DONE, FAILED, INTERRUPTED = "running", "done", "failed", "interrupted"
STATE_STYLE = {RUNNING: st.info, DONE: st.success, FAILED: st.error, INTERRUPTED: st.warning}
# Kinds of a row; the screen shows the name of each kind in the session language.
PILOT, MAIN, EVALUATION = "pilot", "main", "evaluation"


@dataclass(frozen=True)
class JobRow:
    """One run or evaluation of the study, with the last process that worked on it."""

    kind: str  # PILOT, MAIN or EVALUATION
    folder: Path
    status: jobs.JobStatus
    run: RunState | None

    @property
    def state(self) -> str:
        if self.status.running:
            return RUNNING
        # The process ended, but the manifest still says "running": the run stopped midway.
        if self.status.exit_code is None or (self.run is not None and self.run.status == "running"):
            return INTERRUPTED
        return DONE if self.status.exit_code == 0 else FAILED


PILOT_PANEL, MAIN_PANEL = "pilot", "main_campaign"


def render(step: SubStep, study: study_session.Study) -> None:
    folders = StudyFolders(study.folder.absolute())
    frozen = select_frozen(folders)
    if frozen is None:
        return
    names = jobs.job_names(folders.logs)
    running = [row.folder.name for row in run_rows(folders, names) if row.status.running]
    if PILOT_PANEL in step.parts:
        number = count_jobs(names, RUN_JOB + PILOT_PREFIX) + 1
        _pilot(study, folders, frozen, number=number, running=running)
    if MAIN_PANEL in step.parts:
        main_runs = count_jobs(names, RUN_JOB) - count_jobs(names, RUN_JOB + PILOT_PREFIX)
        _main_campaign(study, folders, frozen, number=main_runs + 1, running=running)
    # The fragment reads the files again while a process runs; the page stays usable.
    st.fragment(_show_rows, run_every=POLL_SECONDS if running else None)(
        folders, was_running=bool(running)
    )


def select_frozen(folders: StudyFolders) -> FrozenA3 | None:
    manifests = frozen_manifests(folders.frozen_root)
    if not manifests:
        st.warning(t("frozen.none", title=navigation.label_of("freeze", "freeze")))
        return None
    folder = freeze_screen.select_version(t("frozen.in_use"), manifests)
    try:
        frozen = frozen_a3(folder, manifests[folder])
    except ValueError as error:
        st.error(t("frozen.blocked", error=error))
        return None
    # The hash and the file stay one click away: the run and its result come first.
    with st.expander(t("frozen.details", version=frozen.version)):
        st.markdown(
            t(
                "frozen.summary",
                version=frozen.version,
                hash=frozen.a3_sha256,
                config=study_path(frozen.config, folders.root),
            )
        )
    return frozen


def busy_caption(container, running: Sequence[str]) -> None:
    """Say why a start button is off: one process of the study already runs."""
    if running:
        container.caption(t("process.busy", runs=", ".join(running)))


def _pilot(
    study: study_session.Study,
    folders: StudyFolders,
    frozen: FrozenA3,
    *,
    number: int,
    running: Sequence[str],
) -> None:
    st.write(t("pilot.intro"))
    with forms.form_card():
        name, count = st.columns(2)
        name = name.text_input(t("pilot.name", prefix=PILOT_PREFIX), str(number))
        count = count.number_input(t("pilot.count"), min_value=1, value=PILOT_CAMPAIGNS)
    with irreversible_block("pilot"):
        left, right = confirmation_row()
        agreed = left.checkbox(t("pilot.agree"), key="pilot.agree")
        left.caption(t("pilot.warning", title=navigation.label_of("freeze", "freeze")))
        busy_caption(left, running)
        clicked = right.button(
            t("pilot.button"), type="primary", disabled=not agreed or bool(running)
        )
    if not clicked:
        return
    try:
        output = folders.pilot(name)
        args, registry = pilot_command(study.registry, frozen.config, output, campaign_count=count)
    except FileExistsError:
        st.error(t("pilot.exists", name=name))
        return
    except ValueError as error:
        st.error(t("pilot.refused", error=error))
        return
    # The seed purpose is recorded as used (U08) before the run starts.
    if study_session.save_section(study, SECTION, registry[SECTION]):
        start_process(args, folders, RUN_JOB + output.name, t("pilot.started", name=output.name))


def _main_campaign(
    study: study_session.Study,
    folders: StudyFolders,
    frozen: FrozenA3,
    *,
    number: int,
    running: Sequence[str],
) -> None:
    try:
        refuse_changed_registry(study.registry, frozen)
    except ValueError as error:
        st.error(help_links.linked_sections(t("campaign.blocked", error=error)))
        return
    with forms.form_card():
        name = st.text_input(t("campaign.name"), f"campanha-{number}")
    summary = t(
        "campaign.summary",
        campaigns=number_text(frozen.campaign_count),
        methods=frozen.method_count,
        conditions=frozen.condition_count,
        version=frozen.version,
        folder=name,
    )
    with irreversible_block("campaign"):
        left, right = confirmation_row()
        if completed := completed_main_runs(folders):
            names = ", ".join(path.name for path in completed)
            allowed = left.checkbox(t("campaign.another"), key="campaign.another")
            left.caption(t("campaign.completed", runs=names))
        else:
            allowed = left.checkbox(t("campaign.confirm"), key="campaign.confirm")
        left.caption(summary)
        busy_caption(left, running)
        clicked = right.button(
            t("campaign.button"), type="primary", disabled=not allowed or bool(running)
        )
    if not clicked:
        return
    try:
        args = campaign_command(frozen.config, folders.run(name))
    except ValueError as error:
        st.error(t("campaign.refused", error=error))
        return
    start_process(args, folders, RUN_JOB + name, t("campaign.started", name=name))


def _show_rows(folders: StudyFolders, *, was_running: bool) -> None:
    names = jobs.job_names(folders.logs)
    rows = run_rows(folders, names)
    if was_running and not any(row.status.running for row in rows):
        st.rerun()  # a process ended: the start buttons above need the whole page
    st.subheader(t("runs.header"))
    if not rows:
        st.info(t("runs.none"))
    for row in reversed(rows):
        show_row(row, study=folders.root)
    _resume(folders, names, rows)


def _resume(folders: StudyFolders, names: Sequence[str], rows: Sequence[JobRow]) -> None:
    stopped = [
        row for row in rows if row.state != RUNNING and row.run is not None and row.run.resumable
    ]
    if not stopped:
        return  # nothing to resume: the screen stays on the runs and their results
    st.subheader(t("resume.header"))
    st.write(t("resume.intro"))
    for row in stopped:
        run = row.folder.name
        if st.button(t("resume.button", run=run), key=f"resume.{run}"):
            job = f"{RESUME_JOB}{run}-{len(_resumes(names, run)) + 1}"
            start_process(resume_command(row.folder), folders, job, t("resume.started", run=run))


def show_row(row: JobRow, *, study: Path) -> None:
    with st.container(border=True):
        st.markdown(f"**{t('runs.title', kind=t(f'run.kind.{row.kind}'), name=row.folder.name)}**")
        code = row.status.exit_code
        # The exit code only helps when the process did not end well.
        exit_text = "" if code is None or row.state == DONE else t("run.exit_code", code=code)
        STATE_STYLE[row.state](t("run.state", state=t(f"run.state.{row.state}"), exit=exit_text))
        if row.run is not None:
            total = number_text(row.run.campaign_count)
            campaigns = ", ".join(
                f"{condition} {number_text(done)}/{total}"
                for condition, done in row.run.completed_campaigns.items()
            )
            st.markdown(
                t(
                    "run.progress",
                    pairs=number_text(row.run.completed_pairs),
                    campaigns=campaigns,
                    seconds=number_text(row.run.elapsed_seconds, decimals=1),
                )
            )
            if row.run.error:
                st.error(t("run.manifest_error", error=row.run.error))
        st.caption(t("run.folder", folder=study_path(row.folder, study)))
        show_log(row.status, expanded=row.state in {FAILED, INTERRUPTED})


def show_log(status: jobs.JobStatus, *, expanded: bool) -> None:
    """The last lines of the process log, closed unless they explain a failure."""
    with st.expander(t("log.tail"), expanded=expanded):
        st.code("\n".join(status.log_tail) or t("log.empty"), language=None)


def run_rows(folders: StudyFolders, names: Sequence[str]) -> list[JobRow]:
    """Pilot and main campaign runs, each with its last process (start or resume)."""
    rows = []
    for name in names:
        if name.startswith(RUN_JOB):
            run = name.removeprefix(RUN_JOB)
            last = max(_resumes(names, run), key=_resume_number, default=name)
            folder = folders.run(run)
            kind = PILOT if run.startswith(PILOT_PREFIX) else MAIN
            status = jobs.job_status(folders.logs, last)
            rows.append(JobRow(kind, folder, status, run_state(folder)))
    return rows


def evaluation_rows(folders: StudyFolders, names: Sequence[str]) -> list[JobRow]:
    return [
        JobRow(
            EVALUATION,
            folders.evaluation(name.removeprefix(EVALUATION_JOB)),
            jobs.job_status(folders.logs, name),
            None,
        )
        for name in names
        if name.startswith(EVALUATION_JOB)
    ]


def _resumes(names: Sequence[str], run: str) -> list[str]:
    prefix = RESUME_JOB + run + "-"
    return [n for n in names if n.startswith(prefix) and n.removeprefix(prefix).isdigit()]


def _resume_number(name: str) -> int:
    return int(name.rpartition("-")[2])


def count_jobs(names: Sequence[str], prefix: str) -> int:
    return sum(name.startswith(prefix) for name in names)


def start_process(args: list[str], folders: StudyFolders, job: str, message: str) -> None:
    try:
        log = jobs.start_job(args, jobs_dir=folders.logs, name=job)
    except FileExistsError:
        st.error(t("process.exists", job=job))
        return
    except jobs.InvalidJobName:
        st.error(t("process.invalid_name", job=job))
        return
    except ValueError as error:
        st.error(t("process.refused", error=error))
        return
    study_session.flash(t("process.log", message=message, log=study_path(log, folders.root)))
