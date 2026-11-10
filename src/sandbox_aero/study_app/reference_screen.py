"""T4 reference screen: reference r of each condition and Gate 3.

The core builds the ``study-reference`` command, reads the completed stages and fills
``r``; the process adapter runs the command. The run state comes from the files (job
record, log and stage summaries), so it survives a page reload.
"""

from pathlib import Path
from typing import Any

import streamlit as st

from sandbox_aero.study.protocol_runs import (
    StudyFolders,
    fill_reference_from_summary,
    final_reference,
    reference_command,
    reference_in_use,
    reference_stages,
)
from sandbox_aero.study_app import contract_screen, gate_panel, jobs, navigation, study_session
from sandbox_aero.study_app.i18n import t

KEY = "reference"
GATE = 3
SECTION = "a3"
JOB_PREFIX = "referencia-"  # job name of a reference run in the study logs
POLL_SECONDS = 2.0
NO_R = "sem r"
STAGE_LABELS = {"preliminary": "preliminar", "final": "final"}


def render() -> None:
    st.title(navigation.title(KEY))
    study_session.show_flash()
    study = study_session.open_study()
    if study is None:
        return
    st.write(
        "Rode a referência r das condições sem r (U01, v1.0 §10). Use o r do último estágio "
        "que atingiu a meta de precisão. Depois, confira o Gate 3 e peça a aprovação de uma "
        "pessoa."
    )
    folders = StudyFolders(study.folder.absolute())
    conditions = _conditions(study.registry)
    _show_conditions(conditions)
    runs = _runs(folders)
    missing = [str(c.get("name")) for c in conditions if c.get("reference") is None]
    if missing:
        _start_run(study, folders, missing, number=len(runs) + 1)
    elif conditions:
        st.success("Todas as condições têm r.")
    if runs:
        running = any(jobs.job_status(folders.logs, JOB_PREFIX + name).running for name in runs)
        # The fragment reads the files again while a run is going; the page stays usable.
        st.fragment(_show_runs, run_every=POLL_SECONDS if running else None)(folders, runs)
    gate_panel.render_gate(study, GATE, unsaved=False)


def _conditions(registry: dict[str, Any]) -> list[dict[str, Any]]:
    execution = registry[SECTION]["execucao"] or {}
    return [c for c in execution.get("conditions") or [] if isinstance(c, dict)]


def _show_conditions(conditions: list[dict[str, Any]]) -> None:
    st.header("Condições")
    if not conditions:
        screen = navigation.title(contract_screen.KEY)
        st.info(f"O estudo não tem condições. Inclua as condições na tela {screen}.")
        return
    rows = []
    for condition in conditions:
        reference = condition.get("reference") or {}
        rows.append(
            {
                "Condição": str(condition.get("name")),
                "r": str(reference.get("value", NO_R)),
                "Fonte de r": str(reference.get("source", "—")),
            }
        )
    st.table(rows)


def _start_run(
    study: study_session.Study, folders: StudyFolders, missing: list[str], *, number: int
) -> None:
    st.header("Rodar referência")
    st.write(f"Condições sem r: {', '.join(missing)}.")
    name = st.text_input("Nome da rodada de referência", f"ref-{number}")
    if not st.button("Rodar referência", type="primary"):
        return
    try:
        args = reference_command(study.registry, folders.reference(name))
        log = jobs.start_job(args, jobs_dir=folders.logs, name=JOB_PREFIX + name)
    except FileExistsError:
        st.error(f"A rodada de referência {name} já existe. Escolha outro nome.")
        return
    except ValueError as error:
        st.error(f"A referência não foi iniciada. {error}")
        return
    study_session.flash(f"Referência {name} iniciada. O log fica em {log}.")


def _runs(folders: StudyFolders) -> tuple[str, ...]:
    names = jobs.job_names(folders.logs)
    return tuple(name.removeprefix(JOB_PREFIX) for name in names if name.startswith(JOB_PREFIX))


def _show_runs(folders: StudyFolders, runs: tuple[str, ...]) -> None:
    study = study_session.open_study()  # a fragment rerun reads the registry again
    if study is None:
        return
    st.header("Rodadas de referência")
    for name in reversed(runs):
        with st.container(border=True):
            st.subheader(f"Rodada {name}")
            _show_job(jobs.job_status(folders.logs, JOB_PREFIX + name))
            for condition in _conditions(study.registry):
                _show_stages(study, folders.reference(name), str(condition.get("name")), name)


def _show_job(status: jobs.JobStatus) -> None:
    if status.running:
        st.info(f"O processo está rodando. A tela confere o estado a cada {POLL_SECONDS:g} s.")
    elif status.exit_code == 0:
        st.success("O processo terminou sem erro.")
    elif status.exit_code is None:
        st.error("O processo parou sem código de saída. Veja o log.")
    else:
        st.error(f"O processo falhou com o código {status.exit_code}. Veja o log.")
    st.caption("Últimas linhas do log")
    st.code("\n".join(status.log_tail) or "(log vazio)", language=None)


def _show_stages(study: study_session.Study, reference_dir: Path, condition: str, run: str) -> None:
    stages = reference_stages(reference_dir, condition)
    if not stages:
        return
    st.markdown(f"**Condição {condition}:** último estágio concluído: {_label(stages[-1].name)}.")
    st.table(
        [
            {
                "Estágio": _label(stage.name),
                "Execuções": stage.sample_count,
                "Média": stage.mean,
                "Semi-largura relativa": stage.relative_half_width,
                "Meta de precisão": "atingida" if stage.precision_target_met else "não atingida",
            }
            for stage in stages
        ]
    )
    try:
        stage = final_reference(reference_dir, condition)
    except ValueError as error:
        st.caption(str(error))
        return
    st.write(f"r = {stage.mean!r}, do estágio {_label(stage.name)}.")
    if reference_in_use(study.registry, condition, stage.summary_path):
        st.caption(t("reference.in_use", condition=condition))
    elif st.button(t("reference.use"), key=f"use-r.{run}.{condition}"):
        _use_r(study, condition, stage.summary_path)


def _use_r(study: study_session.Study, condition: str, summary_path: Path) -> None:
    try:
        registry = fill_reference_from_summary(study.registry, condition, summary_path)
    except ValueError as error:
        st.error(f"O r não foi preenchido. {error}")
        return
    if study_session.save_section(study, SECTION, registry[SECTION]):
        study_session.flash(f"r da condição {condition} preenchido em {study.registry_path}.")


def _label(stage: str) -> str:
    return STAGE_LABELS.get(stage, stage.replace("extension-", "extensão "))
