"""The open study of the session: its folder in ``st.session_state``, its files on disk.

The session keeps only the folder path and screen messages. The folder path is also in
the page address (``?estudo=``), so a page reload keeps the study open. Every read goes to
the files, which are the source of truth; a screen reads them again after it writes.
"""

import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import streamlit as st

from sandbox_aero.study.protocol_freeze import APPROVALS_FILE, load_approvals
from sandbox_aero.study.protocol_registry import REGISTRY_FILE, load_registry, save_registry
from sandbox_aero.study_app import navigation
from sandbox_aero.study_app.i18n import t

STUDY_DIR = "study_dir"
STUDY_QUERY = "estudo"  # page address parameter with the open study folder
FLASH = "flash"
# Errors of an unreadable study: missing file, invalid JSON, unknown key.
READ_ERRORS = (OSError, ValueError)
LOGGER = logging.getLogger(__name__)  # the technical text of a refusal goes to the log


@dataclass(frozen=True)
class Study:
    folder: Path
    registry: dict[str, Any]
    approvals: dict[str, Any]

    @property
    def registry_path(self) -> Path:
        return self.folder / REGISTRY_FILE

    @property
    def approvals_path(self) -> Path:
        return self.folder / APPROVALS_FILE


def read_study(folder: Path) -> Study:
    """Registry and approvals of ``folder``; raises one of ``READ_ERRORS``."""
    registry = load_registry(folder / REGISTRY_FILE)
    return Study(folder, registry, load_approvals(folder / APPROVALS_FILE))


def read_error(folder: Path, error: Exception) -> str:
    """The reason in plain words; the technical text goes to the log, not to the screen."""
    if isinstance(error, FileNotFoundError):
        return t("session.no_registry", folder=folder, file=REGISTRY_FILE)
    LOGGER.warning("study %s unreadable: %r", folder, error)
    return t("session.unreadable", folder=folder, file=REGISTRY_FILE)


def open_folder() -> Path | None:
    """Folder of the open study; after a page reload it comes back from the page address."""
    folder = st.session_state.get(STUDY_DIR)
    if not folder:
        folder = st.query_params.get(STUDY_QUERY)
        if not folder:
            return None
        st.session_state[STUDY_DIR] = folder
    if st.query_params.get(STUDY_QUERY) != folder:
        st.query_params[STUDY_QUERY] = folder
    return Path(folder)


def set_open_folder(folder: Path) -> None:
    """Make ``folder`` the open study of the session and of the page address."""
    path = str(folder.expanduser().absolute())
    st.session_state[STUDY_DIR] = path
    st.query_params[STUDY_QUERY] = path


def close_study() -> None:
    st.session_state.pop(STUDY_DIR, None)
    st.query_params.pop(STUDY_QUERY, None)


def open_study() -> Study | None:
    """The open study, read from disk; None, with a visible message, if there is none."""
    folder = open_folder()
    if folder is None:
        st.info(t("session.no_study", title=navigation.name(navigation.STUDY)))
        return None
    try:
        return read_study(folder)
    except READ_ERRORS as error:
        st.error(read_error(folder, error))
        return None


def save_section(study: Study, section: str, values: dict[str, Any]) -> bool:
    """Write one registry section; a refused registry becomes a visible message."""
    try:
        save_registry({**study.registry, section: values}, study.registry_path)
    except ValueError as error:
        LOGGER.warning("registry section %s refused: %r", section, error)
        st.error(t("session.not_saved"))
        return False
    return True


def flash(message: str) -> None:
    """Keep a success message for the next run and run the app again from the files."""
    keep_flash(message)
    st.rerun()


def keep_flash(message: str) -> None:
    """Keep a success message for the run that follows a button callback."""
    st.session_state[FLASH] = message


def show_flash() -> None:
    if message := st.session_state.pop(FLASH, None):
        st.success(message)
