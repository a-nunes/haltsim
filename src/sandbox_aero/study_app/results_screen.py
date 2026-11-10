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

KEY = "results"
TABS = {
    A4_FILE: "Registro de resultados (A4)",
    A5_FILE: "Declaração de adequação (A5)",
    EXPECTATIONS_FILE: "Expectativas × resultado (U26)",
    METHODOLOGY_FILE: "Avaliação da metodologia",
}


def render() -> None:
    st.title(navigation.title(KEY))
    study_session.show_flash()
    study = study_session.open_study()
    if study is None:
        return
    st.write(
        "Avalie a campanha principal e gere o registro de resultados (A4) e a declaração de "
        "adequação (A5), com as expectativas × resultado (U26) e a avaliação da metodologia, "
        "que é avaliação da pesquisa (v1.0, Etapa 5 e §3). O HaltSim confere a avaliação "
        "contra o contrato congelado antes de gerar. Uma divergência bloqueia o A5 (v1.0, "
        "§7.4)."
    )
    folders = StudyFolders(study.folder.absolute())
    frozen = execution_screen.select_frozen(folders)
    if frozen is None:
        return
    names = jobs.job_names(folders.logs)
    runs = execution_screen.run_rows(folders, names)
    _evaluate(folders, frozen, runs, number=_evaluation_count(names) + 1)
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
    number: int,
) -> None:
    st.header("1. Avaliar a campanha principal")
    done = [
        row.folder.name
        for row in runs
        if row.state == execution_screen.DONE and row.run and row.run.evaluable
    ]
    if not done:
        st.caption(
            "Nenhuma campanha principal concluída. A avaliação usa só a campanha principal, "
            "porque os dados do piloto não entram na avaliação final. Rode a campanha na tela "
            f"{navigation.title(execution_screen.KEY)}."
        )
        return
    run = st.selectbox("Campanha principal a avaliar", done)
    name = st.text_input("Nome da avaliação", f"avaliacao-{number}")
    st.write(
        f"Número de campanhas: {frozen.campaign_count}, igual ao do contrato congelado "
        f"{frozen.version} (U14)."
    )
    if not st.button("Rodar avaliação"):
        return
    try:
        output = folders.evaluation(name)
        args = evaluate_command(folders.run(run), output, campaigns=frozen.campaign_count)
    except ValueError as error:
        st.error(f"A avaliação não foi iniciada. {error}")
        return
    execution_screen.start_process(
        args, folders, execution_screen.EVALUATION_JOB + name, f"Avaliação {name} iniciada."
    )


def _show_evaluations(folders: StudyFolders, *, was_running: bool) -> None:
    rows = execution_screen.evaluation_rows(folders, jobs.job_names(folders.logs))
    if was_running and not any(row.status.running for row in rows):
        st.rerun()  # an evaluation ended: the record section below needs the whole page
    st.header("Avaliações")
    for row in reversed(rows):
        execution_screen.show_row(row)


def _evaluation_count(names: Sequence[str]) -> int:
    return execution_screen.count_jobs(names, execution_screen.EVALUATION_JOB)


def _record(study: study_session.Study, folders: StudyFolders) -> None:
    st.header("2. Registrar os resultados e declarar a adequação")
    evaluations = completed_evaluations(folders)
    if not evaluations:
        st.caption("Não há avaliação concluída. Avalie a campanha principal acima.")
        return
    evaluation = st.selectbox(
        "Avaliação concluída", tuple(reversed(evaluations)), format_func=lambda path: path.name
    )
    report = folders.report(evaluation.name)
    if report.exists():
        _show_report(report, evaluation)
    else:
        _generate(study, folders, evaluation, report)


def _generate(
    study: study_session.Study, folders: StudyFolders, evaluation: Path, report: Path
) -> None:
    manifests = frozen_manifests(folders.frozen_root)
    frozen = freeze_screen.select_version("Contrato congelado da rodada", manifests)
    st.caption(f"Os quatro arquivos ficam na pasta nova {report}.")
    if not st.button("Gerar A4 e A5", type="primary"):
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
        st.error(f"O A4 e o A5 não foram gerados. {error}")
        return
    study_session.flash(f"A4 e A5 gerados em {report}.")


def _show_report(report: Path, evaluation: Path) -> None:
    st.caption(f"Arquivos gerados em {report}.")
    st.subheader("Resumo da declaração de adequação (A5)")
    st.markdown(a5_overview(evaluation_summary(evaluation)))
    for tab, name in zip(st.tabs(list(TABS.values())), TABS, strict=True):
        with tab:
            text = (report / name).read_text(encoding="utf-8")
            st.download_button(
                f"Baixar {name}",
                text,
                file_name=name,
                mime="text/markdown",
                key=f"download.{name}",
            )
            st.markdown(text)
