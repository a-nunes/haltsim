"""The work folder, the examples and the overview of a study for the start screens.

An overview is what the start screens show of a study without opening it: its sub-step
states, its first sub-step that is not done, the sub-step that "Continuar" opens and the
five-dot stage progress. The rules (study list, last change, recent study, names) live in
``study.work_folder``; this module only shows them.

Every function reads the work folder through ``work_folder()``, so a test or the
``HALTSIM_WORK_FOLDER`` environment variable moves it out of ``outputs/``.
"""

import os
from dataclasses import dataclass
from html import escape
from pathlib import Path

import streamlit as st

from sandbox_aero.study.protocol_runs import StudyFolders
from sandbox_aero.study.work_folder import (
    examples_in,
    most_recent_study,
    recent_study,
    record_recent,
)
from sandbox_aero.study_app import navigation, study_session, substeps
from sandbox_aero.study_app.i18n import t
from sandbox_aero.study_app.substep_states import next_substep, substep_states
from sandbox_aero.study_app.substeps import SubStep

REPOSITORY = Path(__file__).parents[3]
EXAMPLES_FOLDER = REPOSITORY / "examples"
WORK_FOLDER_VARIABLE = "HALTSIM_WORK_FOLDER"
# Outside Git, so the freeze sees a clean tree; the environment variable can move it.
WORK_FOLDER = Path(os.environ.get(WORK_FOLDER_VARIABLE) or REPOSITORY / "outputs" / "estudos")
# Examples with a name and a sentence in the catalogs, in the order the screen shows them.
KNOWN_EXAMPLES = {"estudo-demonstracao": "demo", "estudo-cenario-01": "fuel"}
RECORDED = "recent.recorded"  # the (study, sub-step) pair this session recorded last
DOT_CLASSES = ("done", "current", "pending")


def work_folder() -> Path:
    return WORK_FOLDER


def shown_path(folder: Path) -> str:
    """``folder`` relative to the repository when it is inside it; else the full path."""
    try:
        return folder.absolute().relative_to(REPOSITORY).as_posix()
    except ValueError:
        return str(folder)


@dataclass(frozen=True)
class Example:
    key: str  # file stem: the suggested name of a copy
    path: Path

    @property
    def name(self) -> str:
        code = KNOWN_EXAMPLES.get(self.key)
        return t(f"example.{code}.name") if code else self.key

    @property
    def text(self) -> str:
        code = KNOWN_EXAMPLES.get(self.key)
        return t(f"example.{code}.text") if code else t("example.other.text", file=self.path.name)


def examples() -> tuple[Example, ...]:
    """The examples that load: the known ones first, then the others by name."""
    found = [Example(path.stem, path) for path in examples_in(EXAMPLES_FOLDER)]
    order = list(KNOWN_EXAMPLES)
    return tuple(
        sorted(found, key=lambda e: (order.index(e.key) if e.key in order else len(order), e.key))
    )


@dataclass(frozen=True)
class Overview:
    folder: Path
    following: SubStep | None  # first sub-step not done; None when every one is done
    target: str  # the sub-step that "Continuar" or "Abrir estudo" opens
    error: str | None = None  # the read error in plain words, for an unreadable study

    @property
    def stage(self) -> int | None:
        """Stage of the first sub-step not done; None when the study is complete."""
        return None if self.following is None else navigation.stage_of(self.following.key)

    @property
    def done_stages(self) -> int:
        """Stages before the stage of the first sub-step not done."""
        return len(substeps.STAGES) if self.stage is None else self.stage - 1


def overview(folder: Path, place: str | None = None) -> Overview:
    """Overview of the study in ``folder``; ``place`` is a recorded sub-step to resume.

    The target is ``place`` when it is a sub-step of the map, else the first sub-step not
    done, else (a complete study) the last sub-step.
    """
    first = navigation.all_substeps()[0].key
    try:
        study = study_session.read_study(folder)
        states = substep_states(study.registry, study.approvals, StudyFolders(folder.absolute()))
    except study_session.READ_ERRORS as error:
        return Overview(folder, None, first, study_session.read_error(folder, error))
    following = next_substep(states)
    if place is not None and navigation.substep(place) is not None:
        target = place
    else:
        target = following.key if following else navigation.all_substeps()[-1].key
    return Overview(folder, following, target)


def recorded_overview(folder: Path) -> Overview:
    """Overview of ``folder`` that resumes at its recorded sub-step, if the record is its."""
    recent = recent_study(work_folder())
    if recent is None or not _same(recent.folder, folder):
        return overview(folder)
    return overview(folder, recent.place)


def resume_choice() -> Overview | None:
    """The study of "Continuar de onde parou"; None when there is none.

    It is the open study, else the study opened last, else the study of the work folder
    changed last.
    """
    folder = study_session.open_folder()
    if folder is not None:
        return recorded_overview(folder)
    recent = recent_study(work_folder())
    if recent is not None:
        return overview(recent.folder, recent.place)
    latest = most_recent_study(work_folder())
    return None if latest is None else overview(latest)


def remember(folder: Path, key: str) -> None:
    """Record ``folder`` and the sub-step ``key`` as the last place, once per change."""
    pair = (str(folder), key)
    if st.session_state.get(RECORDED) == pair:
        return
    record_recent(work_folder(), folder, key)
    st.session_state[RECORDED] = pair


def place_words(key: str) -> str:
    """Stage and place of a sub-step: "Etapa 2 · Classificar os métodos · Passo 3 de 5"."""
    stage, place, size = navigation.position(key) or (0, 0, 0)
    return t("start.place", stage=navigation.stage_label(stage), place=place, size=size)


def step_words(view: Overview) -> str:
    """Short progress of a study: "Etapa 2 · passo 3 de 5" or "Todas as etapas concluídas"."""
    if view.following is None:
        return t("start.all_done")
    stage, place, size = navigation.position(view.following.key) or (0, 0, 0)
    return t("start.step", stage=stage, place=place, size=size)


def stage_count_words(view: Overview) -> str:
    """Done stages in words: "1 de 5 etapas concluídas"."""
    return t("start.dots", done=view.done_stages, total=len(substeps.STAGES))


def dots(view: Overview, words: str) -> str:
    """Five stage dots (done green, current ink, later gray) followed by ``words``.

    The dots are a picture of ``words`` plus the done count, which a screen reader reads.
    """
    count, current = len(substeps.STAGES), view.stage
    marks = []
    for number in range(1, count + 1):
        state = 0 if current is None or number < current else (1 if number == current else 2)
        marks.append(f'<span class="hs-dot {DOT_CLASSES[state]}"></span>')
    summary = escape(stage_count_words(view))
    return (
        f'<span class="hs-dots"><span class="hs-dot-row" role="img" aria-label="{summary}">'
        f'{"".join(marks)}</span><span class="hs-dots-text">{escape(words)}</span></span>'
    )


def _same(first: Path, second: Path) -> bool:
    return first.expanduser().absolute() == second.expanduser().absolute()
