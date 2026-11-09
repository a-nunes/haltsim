"""T7 results screen: A4, A5, expectations × result (U26) and methodology assessment.

The core checks a completed evaluation against the frozen A3 and writes the four Markdown
files into a new folder, ``relatorios/<avaliacao>/``. A divergence blocks the A5 (v1.0,
§7.4). The screen shows the core refusal, the files and a summary of the evaluation.
"""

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
    StudyFolders,
    completed_evaluations,
    evaluation_summary,
)
from sandbox_aero.study_app import execution_screen, freeze_screen, study_session

TITLE = "T7 Resultados"
TABS = {
    A4_FILE: "A4",
    A5_FILE: "A5",
    EXPECTATIONS_FILE: "Expectativas × resultado (U26)",
    METHODOLOGY_FILE: "Avaliação da metodologia",
}


def render() -> None:
    st.title(TITLE)
    study_session.show_flash()
    study = study_session.open_study()
    if study is None:
        return
    st.write(
        "Gere e leia o registro de resultados (A4), a declaração de adequação (A5), as "
        "expectativas × resultado (U26) e a avaliação da metodologia, que é avaliação da "
        "pesquisa (v1.0, Etapa 5 e §3). O HaltSim confere a avaliação contra o A3 congelado "
        "antes de gerar. Uma divergência bloqueia o A5 (v1.0, §7.4)."
    )
    folders = StudyFolders(study.folder.absolute())
    evaluations = completed_evaluations(folders)
    if not evaluations:
        st.warning(
            "Não há avaliação concluída. Rode a avaliação da campanha principal na tela "
            f"{execution_screen.TITLE}."
        )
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
    if not manifests:
        st.warning(f"Não há A3 congelado. Congele o A3 na tela {freeze_screen.TITLE}.")
        return
    frozen = freeze_screen.select_version("A3 congelado da rodada", manifests)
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
    st.header("Resumo do A5")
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
