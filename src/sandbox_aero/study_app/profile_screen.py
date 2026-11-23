"""Campaign profile screen: the fields of the campaign profile (A1) and Gate 1.

A sub-step lists the A1 field ids it shows, or the ``gate1`` panel. Saving merges the
fields of the sub-step into the saved A1; the other fields stay as they are.
"""

from sandbox_aero.study.protocol_gates import required_fields
from sandbox_aero.study.protocol_schema import A1_FIELDS, Artifact, FieldSpec
from sandbox_aero.study_app import forms, gate_panel, study_session
from sandbox_aero.study_app.i18n import t
from sandbox_aero.study_app.navigation import Draft
from sandbox_aero.study_app.substeps import SubStep

KEY = "profile"
SECTION = "a1"
GATE = 1
GATE_PANEL = "gate1"


def render(step: SubStep, study: study_session.Study) -> Draft | None:
    specs = forms.specs_of(A1_FIELDS, step.parts)
    draft = _fields(study, specs) if specs else None
    if GATE_PANEL in step.parts:
        gate_panel.render_gate(study, GATE, unsaved=bool(draft and draft.unsaved))
    return draft


def _fields(study: study_session.Study, specs: tuple[FieldSpec, ...]) -> Draft:
    saved = study.registry.get(SECTION) or {}
    with forms.form_card():
        forms.required_note()
        required = required_fields(Artifact.A1, saved)
        shown = forms.section_input(specs, saved, key=SECTION, required=required)

    def save() -> str | None:
        if study_session.save_section(study, SECTION, shown):
            return t("profile.saved", file=study.registry_path.name)
        return None

    return Draft(shown != saved, save)
