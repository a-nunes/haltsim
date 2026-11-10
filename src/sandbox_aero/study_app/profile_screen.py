"""Campaign profile screen: the campaign profile (A1) and Gate 1."""

import streamlit as st

from sandbox_aero.study.protocol_schema import A1_FIELDS
from sandbox_aero.study_app import forms, gate_panel, navigation, study_session
from sandbox_aero.study_app.i18n import t

KEY = "profile"
SECTION = "a1"
GATE = 1


def render() -> None:
    st.title(navigation.title(KEY))
    study_session.show_flash()
    study = study_session.open_study()
    if study is None:
        return
    st.write(t("profile.intro"))
    saved = study.registry.get(SECTION) or {}
    shown = forms.section_input(A1_FIELDS, saved, key=SECTION)
    if st.button(t("common.save"), type="primary") and study_session.save_section(
        study, SECTION, shown
    ):
        study_session.flash(t("profile.saved", file=study.registry_path.name))
    navigation.report_unsaved(shown != saved)
    gate_panel.render_gate(study, GATE, unsaved=shown != saved)
