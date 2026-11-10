"""T1 profile screen: campaign profile (A1) and Gate 1."""

import streamlit as st

from sandbox_aero.study.protocol_schema import A1_FIELDS
from sandbox_aero.study_app import forms, gate_panel, navigation, study_session

KEY = "profile"
SECTION = "a1"
GATE = 1


def render() -> None:
    st.title(navigation.title(KEY))
    study_session.show_flash()
    study = study_session.open_study()
    if study is None:
        return
    st.write(
        "Preencha o perfil da campanha (A1, v1.0 §7.1). Salve, confira o Gate 1 e peça a "
        "aprovação de uma pessoa."
    )
    saved = study.registry.get(SECTION) or {}
    shown = forms.section_input(A1_FIELDS, saved, key=SECTION)
    if st.button("Salvar", type="primary") and study_session.save_section(study, SECTION, shown):
        study_session.flash(f"A1 salvo em {study.registry_path}.")
    gate_panel.render_gate(study, GATE, unsaved=shown != saved)
