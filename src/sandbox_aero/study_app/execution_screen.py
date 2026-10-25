"""T6 execution screen: pilot run, main campaign, resume and evaluation (v0.3, Etapa 4).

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
    evaluate_command,
    frozen_a3,
    pilot_command,
    refuse_changed_registry,
    resume_command,
    run_state,
)
from sandbox_aero.study_app import freeze_screen, jobs, study_session

TITLE = "T6 Execução"
SECTION = "a3"
# Job names in the study logs: rodada-<pasta>, retomada-<pasta>-<k>, avaliacao-<nome>.
RUN_JOB, RESUME_JOB, EVALUATION_JOB = "rodada-", "retomada-", "avaliacao-"
POLL_SECONDS = 2.0
PILOT_CAMPAIGNS = 3
COMPLETED = "completed"  # status of a completed run in its manifest
RUNNING, DONE, FAILED, INTERRUPTED = "rodando", "concluída", "falhou", "interrompida"
STATE_STYLE = {RUNNING: st.info, DONE: st.success, FAILED: st.error, INTERRUPTED: st.warning}


@dataclass(frozen=True)
class _Row:
    """One run or evaluation of the study, with the last process that worked on it."""

    kind: str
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


def render() -> None:
    st.title(TITLE)
    study_session.show_flash()
    study = study_session.open_study()
    if study is None:
        return
    st.write(
        "Rode a Etapa 4 sobre o A3 congelado (v0.3, Fases 4A e 4B): a rodada piloto, se "
        "quiser, e a campanha principal. Depois, retome uma rodada interrompida e avalie a "
        "campanha principal. Cada rodada roda num processo separado. A tela continua livre."
    )
    folders = StudyFolders(study.folder.absolute())
    frozen = _frozen(folders)
    if frozen is None:
        return
    names = jobs.job_names(folders.logs)
    _pilot(study, folders, frozen, number=_count(names, RUN_JOB + PILOT_PREFIX) + 1)
    main_runs = _count(names, RUN_JOB) - _count(names, RUN_JOB + PILOT_PREFIX)
    _main_campaign(study, folders, frozen, number=main_runs + 1)
    running = any(row.status.running for row in _rows(folders, names))
    # The fragment reads the files again while a process runs; the page stays usable.
    st.fragment(_show_rows, run_every=POLL_SECONDS if running else None)(folders, frozen)


def _frozen(folders: StudyFolders) -> FrozenA3 | None:
    manifests = frozen_manifests(folders.frozen_root)
    if not manifests:
        st.warning(
            "Não há A3 congelado. A Etapa 4 roda só sobre um A3 congelado. Congele o A3 na "
            f"tela {freeze_screen.TITLE}."
        )
        return None
    folder = st.selectbox(
        "A3 congelado em uso",
        tuple(reversed(manifests)),
        format_func=lambda path: f"Versão {manifests[path]['version']} ({path.name})",
    )
    try:
        frozen = frozen_a3(folder, manifests[folder])
    except ValueError as error:
        st.error(f"A execução está bloqueada. {error}")
        return None
    st.markdown(
        f"Versão do A3 congelado: **{frozen.version}**  \n"
        f"Hash do A3 (SHA-256): `{frozen.a3_sha256}`  \n"
        f"Configuração congelada: `{frozen.config}`"
    )
    return frozen


def _pilot(
    study: study_session.Study, folders: StudyFolders, frozen: FrozenA3, *, number: int
) -> None:
    st.header("1. Rodada piloto (opcional)")
    st.write(
        "A rodada piloto é exploratória (v0.3, Fase 4A). Ela roda poucas campanhas, com um "
        "propósito de seed próprio. Os dados do piloto não entram na avaliação final "
        "(v0.3, Etapa 4)."
    )
    st.warning(
        "Antes de rodar: a rodada piloto grava o propósito de seed novo no U08 "
        "(used_seed_purposes). Isso muda o A3, e a aprovação do Gate 3 perde a validade. "
        "Depois do piloto, a campanha principal fica bloqueada até você registrar a mudança "
        f"no U27 e congelar uma versão nova na tela {freeze_screen.TITLE} (v0.3, Fase 4A)."
    )
    name = st.text_input(f"Nome da rodada piloto (a pasta começa com {PILOT_PREFIX})", str(number))
    count = st.number_input("Campanhas da rodada piloto", min_value=1, value=PILOT_CAMPAIGNS)
    agreed = st.checkbox("Entendo que, depois do piloto, a campanha principal exige um A3 novo.")
    if not st.button("Rodar rodada piloto", disabled=not agreed):
        return
    try:
        output = folders.pilot(name)
        args, registry = pilot_command(study.registry, frozen.config, output, campaign_count=count)
    except FileExistsError:
        st.error(f"A rodada piloto {name} já existe. Escolha outro nome.")
        return
    except ValueError as error:
        st.error(f"A rodada piloto não foi iniciada. {error}")
        return
    # The seed purpose is recorded as used (U08) before the run starts.
    if study_session.save_section(study, SECTION, registry[SECTION]):
        _start(args, folders, RUN_JOB + output.name, f"Rodada piloto {output.name} iniciada.")


def _main_campaign(
    study: study_session.Study, folders: StudyFolders, frozen: FrozenA3, *, number: int
) -> None:
    st.header("2. Campanha principal")
    try:
        refuse_changed_registry(study.registry, frozen)
    except ValueError as error:
        st.error(f"A campanha principal está bloqueada. {error}")
        return
    st.write(
        f"A campanha principal roda o study-campaign sobre a configuração congelada "
        f"{frozen.version}, com {frozen.campaign_count} campanhas por condição (U14; v0.3, "
        "Fase 4B)."
    )
    name = st.text_input("Nome da rodada da campanha principal", f"campanha-{number}")
    if not st.button("Rodar campanha principal", type="primary"):
        return
    try:
        args = campaign_command(frozen.config, folders.run(name))
    except ValueError as error:
        st.error(f"A campanha principal não foi iniciada. {error}")
        return
    _start(args, folders, RUN_JOB + name, f"Campanha principal {name} iniciada.")


def _show_rows(folders: StudyFolders, frozen: FrozenA3) -> None:
    names = jobs.job_names(folders.logs)
    rows = _rows(folders, names)
    _resume(folders, names, rows)
    _evaluate(folders, frozen, rows, number=_count(names, EVALUATION_JOB) + 1)
    st.header("Rodadas e avaliações")
    if not rows:
        st.info("Nenhuma rodada iniciada neste estudo.")
    evaluations = [_job_row(folders, name) for name in names if name.startswith(EVALUATION_JOB)]
    for row in [*reversed(rows), *reversed(evaluations)]:
        _show_row(row)


def _resume(folders: StudyFolders, names: Sequence[str], rows: Sequence[_Row]) -> None:
    st.header("3. Retomar")
    stopped = [row for row in rows if row.state == INTERRUPTED and row.run is not None]
    if not stopped:
        st.caption("Nenhuma rodada interrompida para retomar.")
        return
    st.write("O study-resume continua a rodada da campanha em que ela parou.")
    for row in stopped:
        run = row.folder.name
        if st.button(f"Retomar {run}", key=f"resume.{run}"):
            job = f"{RESUME_JOB}{run}-{len(_resumes(names, run)) + 1}"
            _start(resume_command(row.folder), folders, job, f"Retomada de {run} iniciada.")


def _evaluate(
    folders: StudyFolders, frozen: FrozenA3, rows: Sequence[_Row], *, number: int
) -> None:
    st.header("4. Avaliar")
    done = [
        row.folder.name
        for row in rows
        if row.state == DONE and row.run is not None and row.run.status == COMPLETED
        if not row.run.exploratory
    ]
    if not done:
        st.caption(
            "Nenhuma campanha principal concluída. A avaliação usa só a campanha principal, "
            "porque os dados do piloto não entram na avaliação final."
        )
        return
    run = st.selectbox("Campanha principal a avaliar", done)
    name = st.text_input("Nome da avaliação", f"avaliacao-{number}")
    st.write(
        f"Número de campanhas: {frozen.campaign_count}, igual ao do A3 congelado "
        f"{frozen.version} (U14)."
    )
    if not st.button("Rodar avaliação"):
        return
    try:
        output = folders.evaluation(name)
    except ValueError as error:
        st.error(f"A avaliação não foi iniciada. {error}")
        return
    args = evaluate_command(folders.run(run), output, campaigns=frozen.campaign_count)
    _start(args, folders, EVALUATION_JOB + name, f"Avaliação {name} iniciada.")


def _show_row(row: _Row) -> None:
    with st.container(border=True):
        st.subheader(f"{row.kind}: {row.folder.name}")
        code = row.status.exit_code
        exit_text = "" if code is None else f" Código de saída: {code}."
        STATE_STYLE[row.state](f"Estado: {row.state}.{exit_text}")
        if row.run is not None:
            campaigns = ", ".join(
                f"{condition} {done}/{row.run.campaign_count}"
                for condition, done in row.run.completed_campaigns.items()
            )
            st.markdown(
                f"Pares campanha–método concluídos: {row.run.completed_pairs} "
                f"(campanhas por condição: {campaigns}).  \n"
                f"Tempo decorrido: {row.run.elapsed_seconds:.1f} s."
            )
            if row.run.error:
                st.error(f"Erro no manifesto da rodada: {row.run.error}")
        st.caption(f"Pasta: {row.folder}")
        st.caption("Últimas linhas do log")
        st.code("\n".join(row.status.log_tail) or "(log vazio)", language=None)


def _rows(folders: StudyFolders, names: Sequence[str]) -> list[_Row]:
    """Pilot and main campaign runs, each with its last process (start or resume)."""
    rows = []
    for name in names:
        if name.startswith(RUN_JOB):
            run = name.removeprefix(RUN_JOB)
            last = max(_resumes(names, run), key=_resume_number, default=name)
            folder = folders.run(run)
            kind = (
                "Rodada piloto (exploratória)"
                if run.startswith(PILOT_PREFIX)
                else "Campanha principal"
            )
            status = jobs.job_status(folders.logs, last)
            rows.append(_Row(kind, folder, status, run_state(folder)))
    return rows


def _job_row(folders: StudyFolders, name: str) -> _Row:
    folder = folders.evaluation(name.removeprefix(EVALUATION_JOB))
    return _Row("Avaliação", folder, jobs.job_status(folders.logs, name), None)


def _resumes(names: Sequence[str], run: str) -> list[str]:
    prefix = RESUME_JOB + run + "-"
    return [n for n in names if n.startswith(prefix) and n.removeprefix(prefix).isdigit()]


def _resume_number(name: str) -> int:
    return int(name.rpartition("-")[2])


def _count(names: Sequence[str], prefix: str) -> int:
    return sum(name.startswith(prefix) for name in names)


def _start(args: list[str], folders: StudyFolders, job: str, message: str) -> None:
    try:
        log = jobs.start_job(args, jobs_dir=folders.logs, name=job)
    except FileExistsError:
        st.error(f"O processo {job} já existe. Escolha outro nome.")
        return
    except ValueError as error:
        st.error(f"O processo não foi iniciado. {error}")
        return
    study_session.flash(f"{message} O log fica em {log}.")
