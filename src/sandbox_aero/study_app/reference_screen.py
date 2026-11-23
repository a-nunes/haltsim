"""Reference screen: reference r of each condition (``reference_r``) and Gate 3 (``gate3``).

The core builds the ``study-reference`` command, reads the completed stages and fills
``r``; the process adapter runs the command. The run state comes from the files (job
record, log and stage summaries), so it survives a page reload.
"""

from pathlib import Path
from typing import Any

import streamlit as st

from sandbox_aero.study.execution_completeness import setting_gaps
from sandbox_aero.study.protocol_runs import (
    StudyFolders,
    fill_reference_from_summary,
    final_reference,
    reference_command,
    reference_in_use,
    reference_stages,
)
from sandbox_aero.study.run_outputs import REPOSITORY
from sandbox_aero.study_app import execution_screen, gate_panel, jobs, navigation, study_session
from sandbox_aero.study_app.formatting import number, percent, study_path
from sandbox_aero.study_app.i18n import t
from sandbox_aero.study_app.setting_texts import show_gaps_by_step
from sandbox_aero.study_app.substeps import SubStep

KEY = "reference"
GATE = 3
SECTION = "a3"
JOB_PREFIX = "referencia-"  # job name of a reference run in the study logs
POLL_SECONDS = 2.0
EXTENSION = "extension-"  # prefix of an extension stage of the reference
STAGES = ("preliminary", "final")


REFERENCE_PANEL, GATE_PANEL = "reference_r", "gate3"


def render(step: SubStep, study: study_session.Study) -> None:
    if REFERENCE_PANEL in step.parts:
        _reference(study)
    if GATE_PANEL in step.parts:
        gate_panel.render_gate(study, GATE)


def _reference(study: study_session.Study) -> None:
    folders = StudyFolders(study.folder.absolute())
    conditions = _conditions(study.registry)
    _show_conditions(conditions, folders.root)
    runs = _runs(folders)
    running = [name for name in runs if jobs.job_status(folders.logs, JOB_PREFIX + name).running]
    missing = [str(c.get("name")) for c in conditions if c.get("reference") is None]
    gaps = setting_gaps(study.registry[SECTION]["execucao"])
    if missing and gaps:
        # The reference runs on the whole configuration; first say what it still misses.
        st.warning(t("reference.incomplete"), icon=":material/info:")
        show_gaps_by_step(gaps, screen=KEY)
    elif missing:
        _start_run(study, folders, missing, position=len(runs) + 1, running=running)
    elif conditions:
        st.success(t("reference.all"))
    if runs:
        # The fragment reads the files again while a run is going; the page stays usable.
        st.fragment(_show_runs, run_every=POLL_SECONDS if running else None)(
            folders, runs, was_running=bool(running)
        )


def _conditions(registry: dict[str, Any]) -> list[dict[str, Any]]:
    execution = registry[SECTION]["execucao"] or {}
    return [c for c in execution.get("conditions") or [] if isinstance(c, dict)]


def _show_conditions(conditions: list[dict[str, Any]], study: Path) -> None:
    st.subheader(t("reference.conditions"))
    if not conditions:
        st.info(t("reference.no_conditions", title=navigation.label_of("contract", "conditions")))
        return
    rows = []
    for condition in conditions:
        reference = condition.get("reference") or {}
        value = reference.get("value")
        rows.append(
            {
                t("reference.condition"): str(condition.get("name")),
                "r": t("reference.no_r") if value is None else number(value),
                t("reference.source"): _source(reference.get("source"), study),
            }
        )
    st.table(rows)


def _source(source: object, study: Path) -> str:
    """Source of ``r``: a summary file shows inside the study folder; other text as it is."""
    if not source:
        return "—"
    # The core keeps the summary path relative to the repository root.
    shown = study_path((REPOSITORY / str(source)).resolve(), study.resolve())
    return str(source) if Path(shown).is_absolute() else shown


def _start_run(
    study: study_session.Study,
    folders: StudyFolders,
    missing: list[str],
    *,
    position: int,
    running: list[str],
) -> None:
    st.subheader(t("reference.run.header"))
    st.write(t("reference.missing", conditions=", ".join(missing)))
    name = st.text_input(t("reference.run.name"), f"ref-{position}")
    execution_screen.busy_caption(st, running)
    if not st.button(t("reference.run.button"), type="primary", disabled=bool(running)):
        return
    try:
        args = reference_command(study.registry, folders.reference(name))
        log = jobs.start_job(args, jobs_dir=folders.logs, name=JOB_PREFIX + name)
    except FileExistsError:
        st.error(t("reference.run.exists", name=name))
        return
    except jobs.InvalidJobName:
        st.error(t("process.invalid_name", job=JOB_PREFIX + name))
        return
    except ValueError as error:
        st.error(t("reference.run.refused", error=error))
        return
    message = t("reference.run.started", name=name)
    study_session.flash(t("process.log", message=message, log=study_path(log, folders.root)))


def _runs(folders: StudyFolders) -> tuple[str, ...]:
    names = jobs.job_names(folders.logs)
    return tuple(name.removeprefix(JOB_PREFIX) for name in names if name.startswith(JOB_PREFIX))


def _show_runs(folders: StudyFolders, runs: tuple[str, ...], *, was_running: bool) -> None:
    study = study_session.open_study()  # a fragment rerun reads the registry again
    if study is None:
        return
    if was_running and not any(
        jobs.job_status(folders.logs, JOB_PREFIX + name).running for name in runs
    ):
        st.rerun()  # the run ended: the conditions table and the start button need the page
    st.subheader(t("reference.runs"))
    for name in reversed(runs):
        with st.container(border=True):
            st.markdown(f"**{t('reference.run.title', name=name)}**")
            _show_job(jobs.job_status(folders.logs, JOB_PREFIX + name))
            for condition in _conditions(study.registry):
                _show_stages(study, folders.reference(name), str(condition.get("name")), name)


def _show_job(status: jobs.JobStatus) -> None:
    if status.running:
        st.info(t("process.running", seconds=number(POLL_SECONDS)))
    elif status.exit_code == 0:
        st.success(t("process.ok"))
    elif status.exit_code is None:
        st.error(t("process.no_exit"))
    else:
        st.error(t("process.failed", code=status.exit_code))
    execution_screen.show_log(status, expanded=status.exit_code not in (0, None))


def _show_stages(study: study_session.Study, reference_dir: Path, condition: str, run: str) -> None:
    stages = reference_stages(reference_dir, condition)
    if not stages:
        return
    st.markdown(t("reference.last_stage", condition=condition, stage=_label(stages[-1].name)))
    met = {True: t("reference.target_met"), False: t("reference.target_missed")}
    st.table(
        [
            {
                t("reference.stage"): _label(stage.name),
                t("reference.executions"): number(stage.sample_count),
                t("reference.mean"): number(stage.mean),
                t("reference.half_width"): percent(stage.relative_half_width, decimals=2),
                t("reference.target"): met[bool(stage.precision_target_met)],
            }
            for stage in stages
        ]
    )
    try:
        stage = final_reference(reference_dir, condition)
    except ValueError as error:
        st.caption(str(error))
        return
    st.write(t("reference.r", value=number(stage.mean), stage=_label(stage.name)))
    if reference_in_use(study.registry, condition, stage.summary_path):
        st.caption(t("reference.in_use", condition=condition))
    elif st.button(t("reference.use"), key=f"use-r.{run}.{condition}"):
        _use_r(study, condition, stage.summary_path)


def _use_r(study: study_session.Study, condition: str, summary_path: Path) -> None:
    try:
        registry = fill_reference_from_summary(study.registry, condition, summary_path)
    except ValueError as error:
        st.error(t("reference.fill_refused", error=error))
        return
    if study_session.save_section(study, SECTION, registry[SECTION]):
        study_session.flash(
            t("reference.filled", condition=condition, file=study.registry_path.name)
        )


def _label(stage: str) -> str:
    """Name of a reference stage: preliminar, final or extensão <k>."""
    if stage.startswith(EXTENSION):
        return t("reference.stage.extension", number=stage.removeprefix(EXTENSION))
    return t(f"reference.stage.{stage}") if stage in STAGES else stage
