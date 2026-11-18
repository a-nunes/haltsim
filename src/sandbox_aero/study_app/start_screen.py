"""The start screen (Início): what HaltSim does, where to resume and how to start.

The screen shows the name, the subtitle, one sentence, the five stages of a study, the card
"Continuar de onde parou" and three action cards. An action card starts the guided path
(``start_path``); the path takes the place of the screen until it ends or the person goes
back.
"""

from html import escape
from pathlib import Path

import streamlit as st

from sandbox_aero.study_app import navigation, start_path, study_overview, study_session, substeps
from sandbox_aero.study_app.i18n import t


def render() -> None:
    if start_path.active():
        study_session.show_flash()
        start_path.render()
        return
    with st.container(key="hs-start"):
        st.title(t("app.name"), anchor=False)
        st.html(f'<p class="hs-subtitle">{escape(t("app.subtitle"))}</p>')
        st.write(t("start.intro"))
        _stages()
        study_session.show_flash()
        _resume_card()
        st.header(t("start.begin"), anchor=False)
        for column, path in zip(st.columns(len(start_path.PATHS)), start_path.PATHS):
            with column:
                _action_card(path)
        with st.container(horizontal=True, horizontal_alignment="center", key="hs-help-link"):
            st.button(
                t("nav.help"),
                key="start.help",
                type="tertiary",
                on_click=navigation.go_to,
                args=(navigation.HELP,),
            )


def _stages() -> None:
    """The five stages of a study, small and gray: a map, not a progress."""
    items = "".join(
        f'<li><span class="number">{stage.number}</span>'
        f'<span class="name">{escape(t(f"stage.{stage.number}"))}</span></li>'
        for stage in substeps.STAGES
    )
    st.html(f'<ol class="hs-stage-map" aria-label="{escape(t("start.stages"))}">{items}</ol>')


def _resume_card() -> None:
    """The study to resume, its place and progress; hidden when there is no study."""
    view = study_overview.resume_choice()
    if view is None:
        return
    is_open = study_session.open_folder() is not None
    name = view.folder.name
    with st.container(key="hs-resume"):
        text, actions = st.columns((3, 1), vertical_alignment="center")
        with text:
            st.header(t("start.resume.title"), anchor=False)
            st.markdown(f"**{name}**")
            if view.error is not None:
                st.error(view.error)
            else:
                st.caption(study_overview.place_words(view.target))
                count = study_overview.stage_count_words(view)
                st.html(study_overview.dots(view, count))
        with actions:
            if view.error is None:
                st.button(
                    t("start.resume.go"),
                    key="start.resume",
                    type="primary",
                    on_click=_resume,
                    args=(view.folder, view.target),
                    help=t("nav.opens", title=navigation.label(view.target)),
                    width="stretch",
                )
            if is_open:
                st.button(
                    t("study.close"),
                    key="start.close",
                    on_click=_close,
                    args=(name,),
                    width="stretch",
                )


def _resume(folder: Path, key: str) -> None:
    study_session.set_open_folder(folder)
    navigation.go_to(key)


def _close(name: str) -> None:
    study_session.close_study()
    study_session.keep_flash(t("study.closed", name=name))


def _action_card(path: str) -> None:
    """An icon, a title and one sentence; the whole card is the button of its title."""
    with st.container(key=f"hs-action-{path}", border=True, height="stretch"):
        st.markdown(f":material/{start_path.ICONS[path]}:")
        st.button(
            t(f"start.action.{path}.title"),
            key=f"start.choose.{path}",
            type="tertiary",
            on_click=start_path.begin,
            args=(path,),
        )
        st.caption(t(f"start.action.{path}.text"))
