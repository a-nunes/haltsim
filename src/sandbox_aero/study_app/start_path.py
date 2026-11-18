"""The guided path of the start screen: one decision per screen, in three steps.

Step 1 ("O que você quer fazer") is the action card that the person chose on the start
screen. Step 2 ("Escolher") picks a study of the work folder, the name of a new study or
an example and the name of its copy. Step 3 ("Confirmar") states what happens and does it.
The state of the path lives in the session under ``navigation.START_PATH``; a page reload
or any move to a sub-step leaves the path. Nothing is overwritten: the core refuses an
existing folder.
"""

from html import escape
from pathlib import Path
from typing import Any

import streamlit as st

from sandbox_aero.study.protocol_registry import (
    create_study,
    free_study_folder,
    load_registry,
    new_registry,
    study_folders_in,
)
from sandbox_aero.study.work_folder import MAX_NAME_LENGTH, last_changed, study_name_problem
from sandbox_aero.study_app import navigation, study_overview, study_session
from sandbox_aero.study_app.formatting import date_time
from sandbox_aero.study_app.i18n import t
from sandbox_aero.study_app.stage_navigation import CHECK_MARK
from sandbox_aero.study_app.study_overview import Overview

OPEN, NEW, COPY = "open", "new", "copy"
PATHS = (OPEN, NEW, COPY)
ICONS = {OPEN: "folder_open", NEW: "create_new_folder", COPY: "content_copy"}
CHOOSE, CONFIRM = 2, 3  # the steps after the choice of the path
NEW_STUDY = "novo-estudo"  # suggested name of a new study
NEW_NAME, OUTSIDE_FOLDER = "start.new.name", "start.open.outside"  # widget keys
COPY_NAME = "start.copy.name."  # widget key prefix, one per example
# Folder icons of the tree; the style draws them (``st.html`` drops inline SVG).
FOLDER_ICON = '<span class="hs-folder" aria-hidden="true"></span>'
OPEN_FOLDER_ICON = '<span class="hs-folder open" aria-hidden="true"></span>'


def begin(path: str) -> None:
    """Start the path ``path`` at the step "Escolher"; an action card calls it."""
    st.session_state[navigation.START_PATH] = {"path": path, "step": CHOOSE}


def active() -> bool:
    return isinstance(st.session_state.get(navigation.START_PATH), dict)


def render() -> None:
    state = _state()
    path, step = state["path"], state["step"]
    _indicator(path, step)
    screens = {
        OPEN: (_choose_study, _confirm_open),
        NEW: (_name_study, _confirm_new),
        COPY: (_choose_example, _confirm_copy),
    }
    screens[path][step - CHOOSE](state)


def _state() -> dict[str, Any]:
    return st.session_state[navigation.START_PATH]


def _go(step: int, **values: Any) -> None:
    """Move to ``step`` with ``values``; the error of the earlier step goes away."""
    st.session_state[navigation.START_PATH] = {**_state(), "error": None, **values, "step": step}


def _leave() -> None:
    st.session_state.pop(navigation.START_PATH, None)


def _indicator(path: str, step: int) -> None:
    """Three connected steps; step 1 is done and names the chosen action."""
    items = []
    for number in (1, CHOOSE, CONFIRM):
        state = "done" if number < step else ("current" if number == step else "pending")
        marker = ' aria-current="step"' if number == step else ""
        mark = CHECK_MARK if state == "done" else str(number)
        status = t(f"start.action.{path}.title") if number == 1 else ""
        items.append(
            f'<li class="{state}"{marker}><span class="number">{mark}</span>'
            f'<span class="text"><span class="name">{escape(t(f"path.step.{number}"))}</span>'
            f'<span class="status">{escape(status)}</span></span></li>'
        )
    st.html(
        f'<nav aria-label="{escape(t("path.label"))}"><ol class="hs-path">{"".join(items)}'
        "</ol></nav>"
    )


def _footer(next_text: str, on_next: Any, *, disabled: bool = False, args: tuple = ()) -> None:
    """ "Voltar" (to the start screen from step 2) and the forward button, at the right."""
    back = _leave if _state()["step"] == CHOOSE else (lambda: _go(CHOOSE))
    with st.container(horizontal=True, horizontal_alignment="right", key="hs-path-footer"):
        st.button(t("nav.back"), key="path.back", on_click=back)
        st.button(
            next_text,
            key="path.next",
            type="primary",
            on_click=on_next,
            args=args,
            disabled=disabled,
        )


def _show_error() -> None:
    if error := _state().get("error"):
        st.error(error, icon=":material/error:")


# Open another study ------------------------------------------------------------------


def _choose_study(state: dict[str, Any]) -> None:
    work = study_overview.work_folder()
    st.title(t("open.title"))
    st.write(t("open.intro", folder=study_overview.shown_path(work)))
    folders = study_folders_in(work)
    with st.container(key="hs-folder-tree", border=True):
        st.html(
            f'<p class="hs-tree-root">{OPEN_FOLDER_ICON}'
            f"<strong>{escape(study_overview.shown_path(work))}</strong></p>"
        )
        if not folders:
            st.caption(t("open.empty"))
        with st.container(key="hs-tree-studies"):
            for folder in folders:
                _study_row(folder, chosen=state.get("choice") == str(folder))
    with st.expander(t("open.outside"), expanded=state.get("outside", False)):
        st.text_input(t("study.folder"), key=OUTSIDE_FOLDER, placeholder=t("open.outside_hint"))
        st.button(t("open.outside_choose"), key="open.outside", on_click=_choose_outside)
    _show_error()
    _footer(t("path.next"), lambda: _go(CONFIRM), disabled=not state.get("choice"))


def _study_row(folder: Path, *, chosen: bool) -> None:
    view = study_overview.overview(folder)
    if view.error is None:
        progress = study_overview.dots(view, study_overview.step_words(view))
    else:
        progress = f'<span class="hs-dots-text">{escape(t("open.unreadable"))}</span>'
    changed = t("open.changed", date=date_time(last_changed(folder).date().isoformat()))
    shown = "chosen" if chosen else "row"
    with st.container(key=f"hs-study-{shown}-{folder.name}"):
        text, action = st.columns((5, 1), vertical_alignment="center")
        text.html(
            f'<div class="hs-study">{FOLDER_ICON}<strong class="hs-study-name">'
            f"{escape(folder.name)}</strong>{progress}"
            f'<span class="hs-changed">{escape(changed)}</span></div>'
        )
        action.button(
            t("open.chosen") if chosen else t("open.choose"),
            key=f"open.choose.{folder.name}",
            icon=":material/check:" if chosen else None,
            disabled=view.error is not None,
            on_click=_go,
            args=(CHOOSE,),
            kwargs={"choice": str(folder)},
            width="stretch",
        )


def _choose_outside() -> None:
    text = st.session_state.get(OUTSIDE_FOLDER, "").strip()
    if not text:
        _go(CHOOSE, error=t("study.folder_missing"), outside=True)
        return
    folder = Path(text).expanduser().absolute()
    try:
        study_session.read_study(folder)
    except study_session.READ_ERRORS as error:
        _go(CHOOSE, error=study_session.read_error(folder, error), outside=True)
        return
    _go(CONFIRM, choice=str(folder))


def _confirm_open(state: dict[str, Any]) -> None:
    folder = Path(state["choice"])
    view = study_overview.recorded_overview(folder)
    st.title(t("path.confirm.title"))
    st.write(t("open.confirm.intro"))
    _study_summary(folder.name, view)
    _show_error()
    _footer(
        t("open.confirm.go"),
        _open,
        disabled=view.error is not None,
        args=(folder, view.target, t("study.opened", name=folder.name)),
    )


def _study_summary(name: str, view: Overview) -> None:
    with st.container(key="hs-confirm", border=True):
        st.markdown(f"**{name}**")
        st.caption(t("path.confirm.folder", folder=view.folder))
        if view.error is not None:
            st.error(view.error)
            return
        st.html(study_overview.dots(view, study_overview.step_words(view)))
        st.write(t("path.confirm.opens_at", title=navigation.label(view.target)))


def _open(folder: Path, key: str, message: str) -> None:
    """Open ``folder`` at the sub-step ``key``; this also leaves the guided path."""
    study_session.set_open_folder(folder)
    navigation.go_to(key)
    study_session.keep_flash(message)


# Start a new study -------------------------------------------------------------------


def _name_study(state: dict[str, Any]) -> None:
    work = study_overview.work_folder()
    st.title(t("new.title"))
    st.write(t("new.intro", folder=study_overview.shown_path(work)))
    suggested = state.get("name") or free_study_folder(work, NEW_STUDY).name
    st.text_input(
        t("new.name"),
        suggested,
        key=NEW_NAME,
        max_chars=MAX_NAME_LENGTH,
        help=t("new.name_help"),
    )
    _show_error()
    _footer(t("path.next"), _check_name, args=(NEW_NAME, None))


def _check_name(widget: str, example: str | None) -> None:
    """Go to "Confirmar" with the typed name; a refused name stays with its reason."""
    name = st.session_state.get(widget, "").strip()
    problem = study_name_problem(study_overview.work_folder(), name)
    if problem is not None:
        _go(CHOOSE, error=t(f"name.{problem}", name=name), name=name)
        return
    _go(CONFIRM, name=name, **({"choice": example} if example else {}))


def _confirm_new(state: dict[str, Any]) -> None:
    folder = study_overview.work_folder() / state["name"]
    st.title(t("path.confirm.title"))
    st.write(t("new.confirm.intro"))
    with st.container(key="hs-confirm", border=True):
        st.markdown(f"**{state['name']}**")
        st.caption(t("path.confirm.folder", folder=folder))
        first = navigation.all_substeps()[0].key
        st.write(t("path.confirm.opens_at", title=navigation.label(first)))
    _show_error()
    _footer(t("new.confirm.go"), _create, args=(None, folder))


# Copy an example ---------------------------------------------------------------------


def _choose_example(state: dict[str, Any]) -> None:
    work = study_overview.work_folder()
    found = study_overview.examples()
    st.title(t("copy.title"))
    st.write(t("copy.intro"))
    if not found:
        st.warning(t("copy.none", folder=study_overview.shown_path(study_overview.EXAMPLES_FOLDER)))
        _footer(t("path.next"), lambda: None, disabled=True)
        return
    chosen = next((e for e in found if e.key == state.get("choice")), found[0])
    columns = st.columns(min(len(found), 3))
    for index, example in enumerate(found):
        mark = "chosen" if example == chosen else "row"
        with (
            columns[index % len(columns)],
            st.container(key=f"hs-example-{mark}-{index}", border=True),
        ):
            st.markdown(f"**{example.name}**")
            st.caption(example.text)
            st.button(
                t("open.chosen") if example == chosen else t("open.choose"),
                key=f"copy.choose.{example.key}",
                icon=":material/check:" if example == chosen else None,
                on_click=_go,
                args=(CHOOSE,),
                kwargs={"choice": example.key, "name": None},
            )
    named = state.get("name") if state.get("choice") == chosen.key else None
    widget = COPY_NAME + chosen.key
    st.text_input(
        t("copy.name"),
        named or free_study_folder(work, chosen.key).name,
        key=widget,
        max_chars=MAX_NAME_LENGTH,
        help=t("new.name_help"),
    )
    _show_error()
    _footer(t("path.next"), _check_name, args=(widget, chosen.key))


def _confirm_copy(state: dict[str, Any]) -> None:
    example = next(e for e in study_overview.examples() if e.key == state["choice"])
    folder = study_overview.work_folder() / state["name"]
    st.title(t("path.confirm.title"))
    st.write(t("copy.confirm.intro", example=example.name))
    with st.container(key="hs-confirm", border=True):
        st.markdown(f"**{state['name']}**")
        st.caption(t("path.confirm.folder", folder=folder))
        st.write(t("copy.confirm.opens"))
    _show_error()
    _footer(t("copy.confirm.go"), _create, args=(example.path, folder))


def _create(example: Path | None, folder: Path) -> None:
    """Create the study (empty, or a copy of ``example``) and open its first open sub-step."""
    registry = new_registry() if example is None else load_registry(example)
    try:
        create_study(registry, folder)
    except ValueError:
        _go(CONFIRM, error=t("study.folder_exists", folder=folder))
        return
    view = study_overview.overview(folder)
    _open(folder, view.target, t("study.created", name=folder.name))
