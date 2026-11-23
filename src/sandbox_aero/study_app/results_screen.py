"""Results screen (v1.0, Etapa 5): the adequacy declaration first, then the evaluation.

The evaluation runs ``study-evaluate`` on a completed main campaign, in its own process.
The core checks a completed evaluation against the frozen contract and writes four
Markdown files into a new folder, ``relatorios/<avaliacao>/``: the results record (A4), the
adequacy declaration (A5), expectations × result (U26) and the methodology assessment. A
divergence blocks the A5 (v1.0, §7.4). Once the files exist, the screen opens with the
verdict of the A5: the conditional selection, then each candidate with its requirement
outcomes and its A5 state as chips (word, icon and color).
"""

from collections.abc import Sequence
from datetime import date
from pathlib import Path

import streamlit as st

from sandbox_aero.study.adequacy import (
    ADEQUATE,
    INADEQUATE,
    INCOMPATIBLE,
    INSUFFICIENT_EVIDENCE,
    NO_A5_TECHNICALLY_INVALID,
)
from sandbox_aero.study.protocol_freeze import frozen_manifests
from sandbox_aero.study.protocol_report import (
    A4_FILE,
    A5_FILE,
    EXPECTATIONS_FILE,
    METHODOLOGY_FILE,
    ConditionVerdict,
    a5_verdict,
    generate_report,
)
from sandbox_aero.study.protocol_runs import (
    FrozenA3,
    StudyFolders,
    completed_evaluations,
    evaluate_command,
    evaluation_summary,
)
from sandbox_aero.study.requirement_rules import FAILS, INCONCLUSIVE, MEETS, MEETS_WITH_TOLERANCE
from sandbox_aero.study_app import (
    execution_screen,
    freeze_screen,
    help_links,
    jobs,
    navigation,
    study_session,
)
from sandbox_aero.study_app.formatting import demoted_headings, joined, number, study_path
from sandbox_aero.study_app.i18n import PT_BR, language, t
from sandbox_aero.study_app.substeps import SubStep

KEY = "results"
TABS = {
    A4_FILE: "results.tab.a4",
    A5_FILE: "results.tab.a5",
    EXPECTATIONS_FILE: "results.tab.expectations",
    METHODOLOGY_FILE: "results.tab.methodology",
}
REQUIREMENTS = ("S1", "S2", "accuracy")
# Chip of a requirement outcome and of an A5 state: badge color and Material icon.
OUTCOME_CHIPS = {
    MEETS: ("green", "check"),
    MEETS_WITH_TOLERANCE: ("orange", "check"),
    FAILS: ("red", "close"),
    INCONCLUSIVE: ("gray", "remove"),
}
STATE_CHIPS = {
    ADEQUATE: ("green", "check_circle"),
    INADEQUATE: ("red", "cancel"),
    INSUFFICIENT_EVIDENCE: ("gray", "help"),
    INCOMPATIBLE: ("gray", "block"),
    NO_A5_TECHNICALLY_INVALID: ("red", "error"),
}
OTHER_CHIP = ("gray", "remove")
REPORT_HEADING_SHIFT = 2  # the report h1 sits under the h2 of the declaration: it becomes h3


EVALUATE_PANEL, DECLARATION_PANEL = "evaluate", "declaration"


def render(step: SubStep, study: study_session.Study) -> None:
    folders = StudyFolders(study.folder.absolute())
    if DECLARATION_PANEL in step.parts:
        _record(study, folders)  # the verdict comes first
    if EVALUATE_PANEL in step.parts:
        _evaluation(folders)


def _evaluation(folders: StudyFolders) -> None:
    frozen = execution_screen.select_frozen(folders)
    if frozen is None:
        return
    names = jobs.job_names(folders.logs)
    runs = execution_screen.run_rows(folders, names)
    evaluations = execution_screen.evaluation_rows(folders, names)
    running = [row.folder.name for row in evaluations if row.status.running]
    done = [row.folder.name for row in evaluations if row.state == execution_screen.DONE]
    if done and not running:
        # The result of the evaluation is the A4 and the A5 of the next sub-step.
        st.success(
            t(
                "results.evaluate.done",
                name=done[-1],
                title=navigation.label_of("results", "declaration"),
            )
        )
    _evaluate(folders, frozen, runs, position=_evaluation_count(names) + 1, running=running)
    if evaluations:
        # The fragment reads the files again while an evaluation runs; the page stays usable.
        st.fragment(
            _show_evaluations, run_every=execution_screen.POLL_SECONDS if running else None
        )(folders, was_running=running)


def _evaluate(
    folders: StudyFolders,
    frozen: FrozenA3,
    runs: Sequence[execution_screen.JobRow],
    *,
    position: int,
    running: Sequence[str],
) -> None:
    done = [
        row.folder.name
        for row in runs
        if row.state == execution_screen.DONE and row.run and row.run.evaluable
    ]
    if not done:
        st.caption(
            t("results.evaluate.none", title=navigation.label_of("campaign", "main_campaign"))
        )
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
    execution_screen.busy_caption(st, running)
    if not st.button(t("results.evaluate.button"), type="primary", disabled=bool(running)):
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
    st.subheader(t("results.evaluations"))
    for row in reversed(rows):
        execution_screen.show_row(row, study=folders.root)


def _evaluation_count(names: Sequence[str]) -> int:
    return execution_screen.count_jobs(names, execution_screen.EVALUATION_JOB)


def _record(study: study_session.Study, folders: StudyFolders) -> None:
    evaluations = completed_evaluations(folders)
    if not evaluations:
        title = navigation.label_of(KEY, EVALUATE_PANEL)
        st.info(t("results.record.none", title=title))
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
        st.error(help_links.linked_sections(t("results.record.refused", error=error)))
        return
    study_session.flash(t("results.record.done", folder=shown))


def _show_report(report: Path, evaluation: Path, *, study: Path) -> None:
    summary = evaluation_summary(evaluation)
    if summary is not None:
        for verdict in a5_verdict(summary):
            _show_verdict(verdict)
    with st.expander(t("results.files"), icon=":material/description:"):
        st.caption(t("results.record.files", folder=study_path(report, study)))
        if language() != PT_BR:
            st.caption(t("results.record.language"))  # the core writes the files in Portuguese
        labels = [t(key) for key in TABS.values()]
        for tab, (name, key) in zip(st.tabs(labels), TABS.items(), strict=True):
            with tab:
                text = (report / name).read_text(encoding="utf-8")
                st.download_button(
                    t("download.label", document=t(key), file=name),
                    text,
                    file_name=name,
                    mime="text/markdown",
                    icon=":material/download:",
                    key=f"download.{name}",
                )
                st.markdown(demoted_headings(text, REPORT_HEADING_SHIFT))


def _show_verdict(verdict: ConditionVerdict) -> None:
    """Conditional selection of one condition, then each candidate with its chips."""
    st.subheader(t("results.verdict.condition", condition=verdict.condition))
    adequate = joined(verdict.adequate) or t("common.none")
    if verdict.winners:
        st.success(
            t("results.verdict.selected", winners=joined(verdict.winners), adequate=adequate),
            icon=":material/verified:",
        )
    else:
        st.warning(t("results.verdict.no_winner"), icon=":material/report:")
    header = [
        t("results.verdict.candidate"),
        *(t(f"requirement.{name}") for name in REQUIREMENTS),
        t("results.verdict.state"),
    ]
    rows = [
        [
            f"**{candidate.label}**" if candidate.selected else candidate.label,
            *(_outcome_chip(candidate.requirements.get(name)) for name in REQUIREMENTS),
            _state_chip(candidate.state)
            + (f" · **{t('results.verdict.selected_mark')}**" if candidate.selected else ""),
        ]
        for candidate in verdict.candidates
    ]
    st.markdown(_markdown_table(header, rows))
    caveats = [
        f"- {candidate.label}: {'; '.join(candidate.limitations)}."
        for candidate in verdict.candidates
        if candidate.limitations
    ]
    st.markdown(
        "\n".join([f"**{t('results.verdict.caveats')}**", "", *caveats])
        if caveats
        else f"**{t('results.verdict.caveats')}** {t('results.verdict.no_caveats')}"
    )


def _outcome_chip(outcome: str | None) -> str:
    if outcome is None:
        return "—"  # an excluded method has no requirement outcome
    color, icon = OUTCOME_CHIPS.get(outcome, OTHER_CHIP)
    return _chip(color, icon, t(f"outcome.{outcome}") if outcome in OUTCOME_CHIPS else outcome)


def _state_chip(state: str) -> str:
    color, icon = STATE_CHIPS.get(state, OTHER_CHIP)
    return _chip(color, icon, t(f"a5.state.{state}") if state in STATE_CHIPS else state)


def _chip(color: str, icon: str, text: str) -> str:
    """A Markdown badge: the word carries the meaning; icon and color repeat it."""
    return f":{color}-badge[:material/{icon}: {text}]"


def _markdown_table(header: Sequence[str], rows: Sequence[Sequence[str]]) -> str:
    lines = [header, ["---"] * len(header), *rows]
    return "\n".join("| " + " | ".join(cells) + " |" for cells in lines)
