"""Results screen (v1.0, Etapa 5): evaluate the main campaign, then record the results.

The evaluation runs ``study-evaluate`` on a completed main campaign, in its own process.
The core checks a completed evaluation against the frozen contract and writes four
Markdown files into a new folder, ``relatorios/<avaliacao>/``: the results record (A4), the
adequacy declaration (A5), expectations × result (U26) and the methodology assessment. A
divergence blocks the A5 (v1.0, §7.4).
"""

from collections.abc import Sequence
from datetime import date
from pathlib import Path

import streamlit as st

from sandbox_aero.study.protocol_freeze import frozen_manifests
from sandbox_aero.study.protocol_report import (
    A4_FILE,
    A5_FILE,
    EXPECTATIONS_FILE,
    METHODOLOGY_FILE,
    a5_overview,
    generate_report,
)
from sandbox_aero.study.protocol_runs import (
    FrozenA3,
    StudyFolders,
    completed_evaluations,
    evaluate_command,
    evaluation_summary,
)
from sandbox_aero.study_app import (
    execution_screen,
    freeze_screen,
    jobs,
    navigation,
    study_session,
)
from sandbox_aero.study_app.formatting import number, study_path
from sandbox_aero.study_app.i18n import PT_BR, language, t

KEY = "results"
TABS = {
    A4_FILE: "results.tab.a4",
    A5_FILE: "results.tab.a5",
    EXPECTATIONS_FILE: "results.tab.expectations",
    METHODOLOGY_FILE: "results.tab.methodology",
}


def render() -> None:
    st.title(navigation.title(KEY))
    study_session.show_flash()
    study = study_session.open_study()
    if study is None:
        return
    st.write(t("results.intro"))
    folders = StudyFolders(study.folder.absolute())
    frozen = execution_screen.select_frozen(folders)
    if frozen is None:
        return
    names = jobs.job_names(folders.logs)
    runs = execution_screen.run_rows(folders, names)
    _evaluate(folders, frozen, runs, position=_evaluation_count(names) + 1)
    evaluations = execution_screen.evaluation_rows(folders, names)
    running = any(row.status.running for row in evaluations)
    if evaluations:
        # The fragment reads the files again while an evaluation runs; the page stays usable.
        st.fragment(
            _show_evaluations, run_every=execution_screen.POLL_SECONDS if running else None
        )(folders, was_running=running)
    _record(study, folders)


def _evaluate(
    folders: StudyFolders,
    frozen: FrozenA3,
    runs: Sequence[execution_screen.JobRow],
    *,
    position: int,
) -> None:
    st.header(t("results.evaluate.header"))
    done = [
        row.folder.name
        for row in runs
        if row.state == execution_screen.DONE and row.run and row.run.evaluable
    ]
    if not done:
        st.caption(t("results.evaluate.none", title=navigation.title(execution_screen.KEY)))
        return
    run = st.selectbox(t("results.evaluate.run"), done)
    name = st.text_input(t("results.evaluate.name"), f"avaliacao-{position}")
    st.write(
        t(
            "results.evaluate.count",
            count=number(frozen.campaign_count),
            version=frozen.version,
        )
    )
    if not st.button(t("results.evaluate.button")):
        return
    try:
        output = folders.evaluation(name)
        args = evaluate_command(folders.run(run), output, campaigns=frozen.campaign_count)
    except ValueError as error:
        st.error(t("results.evaluate.refused", error=error))
        return
    execution_screen.start_process(
        args,
        folders,
        execution_screen.EVALUATION_JOB + name,
        t("results.evaluate.started", name=name),
    )


def _show_evaluations(folders: StudyFolders, *, was_running: bool) -> None:
    rows = execution_screen.evaluation_rows(folders, jobs.job_names(folders.logs))
    if was_running and not any(row.status.running for row in rows):
        st.rerun()  # an evaluation ended: the record section below needs the whole page
    st.header(t("results.evaluations"))
    for row in reversed(rows):
        execution_screen.show_row(row, study=folders.root)


def _evaluation_count(names: Sequence[str]) -> int:
    return execution_screen.count_jobs(names, execution_screen.EVALUATION_JOB)


def _record(study: study_session.Study, folders: StudyFolders) -> None:
    st.header(t("results.record.header"))
    evaluations = completed_evaluations(folders)
    if not evaluations:
        st.caption(t("results.record.none"))
        return
    evaluation = st.selectbox(
        t("results.record.evaluation"),
        tuple(reversed(evaluations)),
        format_func=lambda path: path.name,
    )
    report = folders.report(evaluation.name)
    if report.exists():
        _show_report(report, evaluation, study=folders.root)
    else:
        _generate(study, folders, evaluation, report)


def _generate(
    study: study_session.Study, folders: StudyFolders, evaluation: Path, report: Path
) -> None:
    manifests = frozen_manifests(folders.frozen_root)
    frozen = freeze_screen.select_version(t("results.record.frozen"), manifests)
    shown = study_path(report, folders.root)
    st.caption(t("results.record.folder", folder=shown))
    if not st.button(t("results.record.button"), type="primary"):
        return
    try:
        generate_report(
            evaluation_dir=evaluation,
            frozen_dir=frozen,
            registry=study.registry,
            out_dir=report,
            generated_on=date.today().isoformat(),
        )
    except ValueError as error:
        st.error(t("results.record.refused", error=error))
        return
    study_session.flash(t("results.record.done", folder=shown))


def _show_report(report: Path, evaluation: Path, *, study: Path) -> None:
    st.caption(t("results.record.files", folder=study_path(report, study)))
    if language() != PT_BR:
        st.caption(t("results.record.language"))  # the core writes the files in Portuguese
    st.subheader(t("results.record.overview"))
    st.markdown(a5_overview(evaluation_summary(evaluation)))
    labels = [t(key) for key in TABS.values()]
    for tab, name in zip(st.tabs(labels), TABS, strict=True):
        with tab:
            text = (report / name).read_text(encoding="utf-8")
            st.download_button(
                t("results.download", file=name),
                text,
                file_name=name,
                mime="text/markdown",
                key=f"download.{name}",
            )
            st.markdown(text)
