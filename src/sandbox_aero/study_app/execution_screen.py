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
from sandbox_aero.study_app import freeze_screen, jobs, navigation, study_session
from sandbox_aero.study_app.i18n import t

KEY = "campaign"
SECTION = "a3"
# Job names in the study logs: rodada-<pasta>, retomada-<pasta>-<k>, avaliacao-<nome>.
RUN_JOB, RESUME_JOB, EVALUATION_JOB = "rodada-", "retomada-", "avaliacao-"
POLL_SECONDS = 2.0
PILOT_CAMPAIGNS = 3
RUNNING, DONE, FAILED, INTERRUPTED = "rodando", "concluída", "falhou", "interrompida"
STATE_STYLE = {RUNNING: st.info, DONE: st.success, FAILED: st.error, INTERRUPTED: st.warning}


@dataclass(frozen=True)
class JobRow:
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
    st.title(navigation.title(KEY))
    study_session.show_flash()
    study = study_session.open_study()
    if study is None:
        return
    st.write(
        "Rode a Etapa 4 sobre o contrato congelado: a fase piloto, se quiser, e a fase "
        "campanha principal. Retome uma rodada interrompida ou com falha. Cada rodada roda "
        "num processo separado. A tela continua livre."
    )
    folders = StudyFolders(study.folder.absolute())
    frozen = select_frozen(folders)
    if frozen is None:
        return
    names = jobs.job_names(folders.logs)
    _pilot(study, folders, frozen, number=count_jobs(names, RUN_JOB + PILOT_PREFIX) + 1)
    main_runs = count_jobs(names, RUN_JOB) - count_jobs(names, RUN_JOB + PILOT_PREFIX)
    _main_campaign(study, folders, frozen, number=main_runs + 1)
    running = any(row.status.running for row in run_rows(folders, names))
    # The fragment reads the files again while a process runs; the page stays usable.
    st.fragment(_show_rows, run_every=POLL_SECONDS if running else None)(folders)


def select_frozen(folders: StudyFolders) -> FrozenA3 | None:
    manifests = frozen_manifests(folders.frozen_root)
    if not manifests:
        st.warning(
            "Não há A3 congelado. A Etapa 4 roda só sobre um A3 congelado. Congele o A3 na "
            f"tela {navigation.title(freeze_screen.KEY)}."
        )
        return None
    folder = freeze_screen.select_version("A3 congelado em uso", manifests)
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
        "A rodada piloto é exploratória (v1.0, Etapa 4, piloto). Ela roda poucas "
        "campanhas, com um propósito de semente próprio. Os dados do piloto não entram na "
        "avaliação final (v1.0, Etapa 4)."
    )
    st.warning(
        "Antes de rodar: a rodada piloto grava o propósito de semente novo no U08 "
        "(used_seed_purposes). Isso muda o A3, e a aprovação do Gate 3 perde a validade. "
        "Depois do piloto, a campanha principal fica bloqueada até você registrar a mudança "
        "no U27 e congelar uma versão nova na tela "
        f"{navigation.title(freeze_screen.KEY)} (v1.0, Etapa 4, "
        "piloto)."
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
        start_process(
            args, folders, RUN_JOB + output.name, f"Rodada piloto {output.name} iniciada."
        )


def _main_campaign(
    study: study_session.Study, folders: StudyFolders, frozen: FrozenA3, *, number: int
) -> None:
    st.header("2. Campanha principal")
    try:
        refuse_changed_registry(study.registry, frozen)
    except ValueError as error:
        st.error(f"A campanha principal está bloqueada. {error}")
        return
    st.write(t("campaign.intro"))
    name = st.text_input("Nome da rodada da campanha principal", f"campanha-{number}")
    st.markdown(
        t(
            "campaign.summary",
            campaigns=frozen.campaign_count,
            methods=frozen.method_count,
            conditions=frozen.condition_count,
            version=frozen.version,
            folder=name,
        )
    )
    allowed = True
    if completed := completed_main_runs(folders):
        names = ", ".join(path.name for path in completed)
        st.info(t("campaign.completed", runs=names))
        allowed = st.checkbox(t("campaign.another"), key="campaign.another")
    if not st.button(t("campaign.button"), type="primary", disabled=not allowed):
        return
    try:
        args = campaign_command(frozen.config, folders.run(name))
    except ValueError as error:
        st.error(f"A campanha principal não foi iniciada. {error}")
        return
    start_process(args, folders, RUN_JOB + name, f"Campanha principal {name} iniciada.")


def _show_rows(folders: StudyFolders) -> None:
    names = jobs.job_names(folders.logs)
    rows = run_rows(folders, names)
    _resume(folders, names, rows)
    st.header("Rodadas")
    if not rows:
        st.info("Nenhuma rodada iniciada neste estudo.")
    for row in reversed(rows):
        show_row(row)


def _resume(folders: StudyFolders, names: Sequence[str], rows: Sequence[JobRow]) -> None:
    st.header("3. Retomar uma rodada")
    stopped = [
        row for row in rows if row.state != RUNNING and row.run is not None and row.run.resumable
    ]
    if not stopped:
        st.caption("Nenhuma rodada interrompida ou com falha para retomar.")
        return
    st.write("O study-resume continua a rodada da campanha em que ela parou ou falhou.")
    for row in stopped:
        run = row.folder.name
        if st.button(f"Retomar {run}", key=f"resume.{run}"):
            job = f"{RESUME_JOB}{run}-{len(_resumes(names, run)) + 1}"
            start_process(resume_command(row.folder), folders, job, f"Retomada de {run} iniciada.")


def show_row(row: JobRow) -> None:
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


def run_rows(folders: StudyFolders, names: Sequence[str]) -> list[JobRow]:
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
            rows.append(JobRow(kind, folder, status, run_state(folder)))
    return rows


def evaluation_rows(folders: StudyFolders, names: Sequence[str]) -> list[JobRow]:
    return [
        JobRow(
            "Avaliação",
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
        st.error(f"O processo {job} já existe. Escolha outro nome.")
        return
    except ValueError as error:
        st.error(f"O processo não foi iniciado. {error}")
        return
    study_session.flash(f"{message} O log fica em {log}.")
