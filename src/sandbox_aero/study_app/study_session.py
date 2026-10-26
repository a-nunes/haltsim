"""The open study of the session: its folder in ``st.session_state``, its files on disk.

The session keeps only the folder path and screen messages. Every read goes to the
files, which are the source of truth; a screen reads them again after it writes.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import streamlit as st

from sandbox_aero.study.protocol_freeze import APPROVALS_FILE, load_approvals
from sandbox_aero.study.protocol_registry import REGISTRY_FILE, load_registry, save_registry

STUDY_DIR = "study_dir"
FLASH = "flash"
# Errors of an unreadable study: missing file, invalid JSON, unknown key.
READ_ERRORS = (OSError, ValueError)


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
    if isinstance(error, FileNotFoundError):
        return f"A pasta {folder} não tem o arquivo {REGISTRY_FILE}."
    return f"Não foi possível ler o estudo em {folder}: {error}"


def open_folder() -> Path | None:
    folder = st.session_state.get(STUDY_DIR)
    return Path(folder) if folder else None


def open_study() -> Study | None:
    """The open study, read from disk; None, with a visible message, if there is none."""
    folder = open_folder()
    if folder is None:
        st.info("Nenhum estudo aberto. Abra, crie ou copie um estudo na tela T0 Estudo.")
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
        st.error(f"O registro não foi salvo: {error}")
        return False
    return True


def flash(message: str) -> None:
    """Keep a success message for the next run and run the app again from the files."""
    st.session_state[FLASH] = message
    st.rerun()


def show_flash() -> None:
    if message := st.session_state.pop(FLASH, None):
        st.success(message)
