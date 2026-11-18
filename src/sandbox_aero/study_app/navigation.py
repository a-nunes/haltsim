"""Order and names of the start item and the sub-steps, grouped by stage (Etapa).

The start item (Início) comes before the stages; then come the sub-steps of ``substeps.STAGES``, in
order. The Help item (the methodology text) sits outside the order. The open item lives
in the session under ``SUBSTEP_KEY`` and in the page address (``?passo=``), so a page
reload keeps it. Every function reads the map at call time, so a regrouped map changes
the navigation with no other edit.
"""

from collections.abc import Callable
from dataclasses import dataclass

import streamlit as st

from sandbox_aero.study_app import substeps
from sandbox_aero.study_app.i18n import t
from sandbox_aero.study_app.substeps import SubStep

SUBSTEP_KEY = "substep"
SUBSTEP_QUERY = "passo"  # page address parameter with the open sub-step
HOME = "home"  # the start screen: resume a study or start the guided path
START_PATH = "start.path"  # state of the guided path of the start screen
HELP = "help"  # the methodology text; outside the order of the sub-steps
HELP_FROM = "help.from"  # the item open before Help, for its back button


@dataclass(frozen=True)
class Draft:
    """The edits that a sub-step shows: whether they differ from the files, and how to save.

    ``save`` writes the edits and returns the success message, or ``None`` when the core
    refuses them (the screen already shows why).
    """

    unsaved: bool
    save: Callable[[], str | None]


def all_substeps() -> tuple[SubStep, ...]:
    return tuple(step for stage in substeps.STAGES for step in stage.substeps)


def order() -> tuple[str, ...]:
    """The start item, then every sub-step key, in the order of the methodology."""
    return (HOME, *(step.key for step in all_substeps()))


def substep(key: str) -> SubStep | None:
    """The sub-step of ``key``; ``None`` for the start item and Help."""
    return next((step for step in all_substeps() if step.key == key), None)


def stage_of(key: str) -> int | None:
    """Stage (Etapa) number of a sub-step; ``None`` for the start item."""
    for stage in substeps.STAGES:
        if any(step.key == key for step in stage.substeps):
            return stage.number
    return None


def position(key: str) -> tuple[int, int, int] | None:
    """Stage number, the place of the sub-step in its stage (from 1) and the stage size."""
    for stage in substeps.STAGES:
        keys = [step.key for step in stage.substeps]
        if key in keys:
            return stage.number, keys.index(key) + 1, len(keys)
    return None


def number(key: str) -> str:
    """Order number of a sub-step: "2.3"."""
    found = position(key)
    return "" if found is None else f"{found[0]}.{found[1]}"


def name(key: str) -> str:
    """Name of a sub-step or of the start item, without its number."""
    step = substep(key)
    return t("screen.home") if step is None else t(step.name)


def label(key: str) -> str:
    """Number and name of a sub-step: "2.3 Parâmetros, compatibilidade e elegibilidade"."""
    step = substep(key)
    return name(key) if step is None else f"{number(key)} {name(key)}"


def holding(screen: str, part: str) -> str:
    """Key of the first sub-step of ``screen`` that shows ``part``.

    A text that points to a panel ("rode a referência no passo 4.1 …") finds it here, so
    it stays right after a regrouping.
    """
    for step in all_substeps():
        if step.screen == screen and part in step.parts:
            return step.key
    raise KeyError(f"No sub-step of {screen} shows {part}")


def label_of(screen: str, part: str) -> str:
    return label(holding(screen, part))


def stage_label(number: int) -> str:
    return f"{t('stage.short', number=number)} · {t(f'stage.{number}')}"


def current() -> str:
    """The open sub-step: from the session, else from the page address, else the start."""
    valid = (*order(), HELP)
    key = st.session_state.get(SUBSTEP_KEY)
    if key not in valid:
        key = st.query_params.get(SUBSTEP_QUERY)
        key = key if key in valid else HOME
        st.session_state[SUBSTEP_KEY] = key
    if st.query_params.get(SUBSTEP_QUERY) != key:
        st.query_params[SUBSTEP_QUERY] = key
    return key


def neighbors(key: str) -> tuple[str | None, str | None]:
    """The sub-steps before and after ``key`` in the order."""
    keys = order()
    index = keys.index(key)
    before = keys[index - 1] if index > 0 else None
    after = keys[index + 1] if index < len(keys) - 1 else None
    return before, after


def go_to(key: str) -> None:
    """Open ``key`` on the next run; a button callback or a step before ``st.rerun``.

    Any move leaves the guided path, so the start item opens on the start screen again.
    """
    if key == HELP and st.session_state.get(SUBSTEP_KEY) != HELP:
        st.session_state[HELP_FROM] = st.session_state.get(SUBSTEP_KEY, HOME)
    st.session_state[SUBSTEP_KEY] = key
    st.session_state.pop(START_PATH, None)
    st.session_state.pop(MISSING_SHOWN, None)


def go_button(target: str, text: str, **kwargs: object) -> None:
    """A button that opens ``target``; ``kwargs`` go to ``st.button``."""
    widget_key = kwargs.pop("key", f"go.{target}.{text}")
    st.button(text, on_click=go_to, args=(target,), key=widget_key, **kwargs)


UNSAVED_KEY = "unsaved"
MISSING_KEY = "missing"  # what the required fields of the open sub-step still miss
MISSING_SHOWN = "missing.shown"  # the sub-step whose "Salvar e seguir" was blocked


def clear_unsaved() -> None:
    """Start a run with no unsaved edits and nothing missing; the sub-step reports its own."""
    st.session_state[UNSAVED_KEY] = False
    st.session_state[MISSING_KEY] = []


def report_missing(texts: list[str]) -> None:
    """Record what a required field of the open sub-step still misses, in plain words."""
    st.session_state[MISSING_KEY] = [*st.session_state.get(MISSING_KEY, []), *texts]


def missing() -> list[str]:
    return list(st.session_state.get(MISSING_KEY, []))


def show_missing_here() -> None:
    """After a blocked "Salvar e seguir": the fields of this sub-step show what they miss."""
    st.session_state[MISSING_SHOWN] = st.session_state.get(SUBSTEP_KEY)


def missing_shown() -> bool:
    return st.session_state.get(MISSING_SHOWN) == st.session_state.get(SUBSTEP_KEY)


def report_unsaved(unsaved: bool) -> None:
    """Record whether the open sub-step shows edits that are not saved yet.

    A sub-step switch drops its widgets, and their edits with them; the sidebar and the
    footer warn while this flag is set.
    """
    st.session_state[UNSAVED_KEY] = st.session_state.get(UNSAVED_KEY, False) or unsaved


def has_unsaved() -> bool:
    return bool(st.session_state.get(UNSAVED_KEY, False))
