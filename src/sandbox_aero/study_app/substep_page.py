"""The frame of a sub-step: step line, title, instruction, summaries and footer.

The screen draws only the parts of the sub-step. The footer walks the sub-steps in order:
"Voltar" opens the one before; "Salvar e seguir" saves the edits of the sub-step (its
fields only) and opens the next one, once its required fields are filled; "Salvar
rascunho" saves without that check; a sub-step without fields shows "Seguir".
"""

from collections.abc import Callable

import streamlit as st

from sandbox_aero.study_app import navigation, study_session, summaries
from sandbox_aero.study_app.i18n import known, t
from sandbox_aero.study_app.navigation import Draft
from sandbox_aero.study_app.substeps import SubStep

Renderer = Callable[[SubStep, study_session.Study], Draft | None]


def render(step: SubStep, renderer: Renderer) -> Draft | None:
    """Draw the sub-step ``step``; return the edits it shows (``None`` without fields)."""
    stage, place, size = navigation.position(step.key) or (0, 0, 0)
    st.caption(t("nav.step_line", stage=stage, place=place, size=size))
    st.title(navigation.name(step.key))
    if known(step.intro):
        st.write(t(step.intro))
    study_session.show_flash()
    study = study_session.open_study()
    if study is None:
        return None
    summaries.show(step, study)
    return renderer(step, study)


def footer(key: str, draft: Draft | None) -> None:
    """Back and forward buttons, right-aligned, along the order of the sub-steps.

    "Voltar" is secondary; "Seguir" and "Salvar e seguir" are primary on every sub-step.
    A sub-step with fields also has "Salvar rascunho": it saves without the check of the
    required fields and stays on the sub-step.
    """
    before, after = navigation.neighbors(key)
    missing = navigation.missing()
    if navigation.missing_shown() and missing:
        lines = "\n".join(f"- {text}" for text in missing)
        st.error(f"{t('nav.blocked')}\n\n{lines}", icon=":material/error:")
    if navigation.has_unsaved():
        st.warning(t("nav.unsaved"), icon=":material/edit_note:")
    with st.container(horizontal=True, horizontal_alignment="right", key="hs-footer"):
        if before is not None:
            navigation.go_button(
                before,
                t("nav.back"),
                key="nav.back",
                type="secondary",
                help=t("nav.opens", title=navigation.label(before)),
            )
        if draft is not None:
            _save_draft(draft)
            _save_and_next(draft, after, missing)
        elif after is not None:
            navigation.go_button(
                after,
                t("nav.next"),
                key="nav.next",
                type="primary",
                help=t("nav.opens", title=navigation.label(after)),
            )


def _save_draft(draft: Draft) -> None:
    if not st.button(t("nav.save_draft"), key="nav.save_draft", help=t("nav.draft_help")):
        return
    message = draft.save()
    if message is not None:
        study_session.flash(message)


def _save_and_next(draft: Draft, after: str | None, missing: list[str]) -> None:
    text = t("nav.save_and_next") if after is not None else t("common.save")
    help = t("nav.opens", title=navigation.label(after)) if after is not None else None
    if not st.button(text, type="primary", key="nav.save_next", help=help):
        return
    if missing:
        # Nothing is saved and the sub-step stays open; its fields show what they miss.
        navigation.show_missing_here()
        st.rerun()
    message = draft.save()
    if message is None:
        return
    if after is not None:
        navigation.go_to(after)
    study_session.flash(message)
