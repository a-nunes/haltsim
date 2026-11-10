"""Screen names and order, grouped by the stages (Etapas) of the methodology.

A screen has a stable key; its name comes from the language catalog. Screens refer to each
other by key, so a renamed screen changes in one place.
"""

import streamlit as st

from sandbox_aero.study.study_progress import STEP_STAGES
from sandbox_aero.study_app.i18n import t

SCREEN_KEY = "screen"
STUDY = "study"
SCREENS = (STUDY, *STEP_STAGES)


def title(screen: str) -> str:
    return t(f"screen.{screen}")


def stage(screen: str) -> int | None:
    """Stage (Etapa) of a screen; ``None`` for the study screen, before the stages."""
    return STEP_STAGES.get(screen)


def stage_label(screen: str) -> str:
    number = stage(screen)
    if number is None:
        return t("nav.before_stages")
    return f"{t('stage.short', number=number)} · {t(f'stage.{number}')}"


def go_to(screen: str) -> None:
    """Button callback: open ``screen`` on the next run."""
    st.session_state[SCREEN_KEY] = screen


def go_button(screen: str, label: str, **kwargs: object) -> None:
    st.button(label, on_click=go_to, args=(screen,), key=f"go.{screen}.{label}", **kwargs)


UNSAVED_KEY = "unsaved"


def clear_unsaved() -> None:
    """Start a run with no unsaved edits; the open screen reports its own."""
    st.session_state[UNSAVED_KEY] = False


def report_unsaved(unsaved: bool) -> None:
    """Record whether the open screen shows edits that are not saved yet.

    A screen switch drops the widgets of the screen, and their edits with them; the
    sidebar and the footer warn while this flag is set.
    """
    st.session_state[UNSAVED_KEY] = st.session_state.get(UNSAVED_KEY, False) or unsaved


def has_unsaved() -> bool:
    return bool(st.session_state.get(UNSAVED_KEY, False))
