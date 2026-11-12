"""Contract screen: execution configuration and contract items of the evidence contract (A3).

The person edits ``a3.execucao`` (the ``study-*`` configuration) and ``a3.protocolo``
(the A3 items that the configuration does not keep). A sub-step lists the sections of
the configuration (``scenario``, ``conditions`` ...) and the protocol field ids
(``U08``, ``U26`` ...) that it shows; saving merges them into the saved A3. The panels
``derived_values``, ``contract_items`` and ``precheck`` read the saved contract. The
fields, the comparison set, the derived values and the checks come from the core. The
reference r and Gate 3 are in stage 4.
"""

from dataclasses import replace
from typing import Any

import streamlit as st

from sandbox_aero.study.protocol_gates import precheck_gate3
from sandbox_aero.study.protocol_registry import comparison_set, new_condition
from sandbox_aero.study.protocol_schema import (
    CAMPAIGN_PARTS,
    CONDITION_KIND,
    CONDITION_MODEL_PARTS,
    CONDITION_PARTS,
    EXECUTION_TOP_PARTS,
    PROTOCOL_FIELDS,
    RATE_PARTS,
    RATE_REQUIREMENTS,
    REFERENCE_PLAN_PARTS,
    REQUIREMENT_PARTS,
    SCENARIO_PARTS,
    FieldSpec,
    Part,
    adverse_parts,
)
from sandbox_aero.study_app import forms, gate_panel, navigation, study_session, u_items_view
from sandbox_aero.study_app.formatting import number as number_text
from sandbox_aero.study_app.i18n import t
from sandbox_aero.study_app.navigation import Draft
from sandbox_aero.study_app.substep_states import place
from sandbox_aero.study_app.substeps import SubStep

KEY = "contract"
SECTION = "a3"
EXECUTION, PROTOCOL = "execucao", "protocolo"
CONDITIONS, MODEL, REFERENCE = "conditions", "model", "reference"
EXPECTATIONS = "prior_expectations"
# Protocol field whose parts come from the registry.
ADVERSE = "adverse_assumptions"
# Sections of the execution configuration with fixed parts; "execution" is the top level.
SECTION_PARTS = {
    "scenario": SCENARIO_PARTS,
    "reference_plan": REFERENCE_PLAN_PARTS,
    "campaigns": CAMPAIGN_PARTS,
}
TOP = "execution"
DERIVED, ITEMS, PRECHECK = "derived_values", "contract_items", "precheck"
# Screen state: a revision that each write bumps, so the widgets start again from disk.
REVISION = "a3.revision"


def render(step: SubStep, study: study_session.Study) -> Draft | None:
    saved = study.registry[SECTION]
    key = f"{SECTION}.{st.session_state.get(REVISION, 0)}"
    execution = saved[EXECUTION] or {}
    protocol = saved[PROTOCOL] or {}
    draft = None
    if _edits(step.parts):
        with forms.form_card():
            shown_execution, shown_protocol = _execution_input(
                study.registry, execution, protocol, step.parts, key=key
            )
        shown = {**saved, EXECUTION: shown_execution, PROTOCOL: shown_protocol}
        draft = Draft(shown != saved, lambda: _save(study, shown))
        if CONDITIONS in step.parts:
            unsaved = shown_execution.get(CONDITIONS) != execution.get(CONDITIONS)
            _condition_actions(study, execution.get(CONDITIONS) or [], disabled=unsaved)
    if DERIVED in step.parts:
        u_items_view.show_derived_values(study.registry)
    if ITEMS in step.parts:
        u_items_view.show_u_items(study.registry)
    if PRECHECK in step.parts:
        st.subheader(t("precheck.header"))
        st.caption(t("precheck.help", title=navigation.label_of("reference", "gate3")))
        gate_panel.show_placed(place(precheck_gate3(study.registry), KEY), t("precheck.subject"))
    return draft


def _edits(parts: tuple[str, ...]) -> bool:
    protocol_ids = {spec.id for spec in PROTOCOL_FIELDS}
    editable = {*SECTION_PARTS, TOP, CONDITIONS, "requirements", *protocol_ids}
    return bool(editable & set(parts))


def _execution_input(
    registry: dict[str, Any],
    execution: dict[str, Any],
    protocol: dict[str, Any],
    parts: tuple[str, ...],
    *,
    key: str,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Draw the sections and protocol fields of ``parts``, in their order."""
    shown, protocol = dict(execution), dict(protocol)
    specs = {spec.id: spec for spec in PROTOCOL_FIELDS}
    for part in parts:
        if part in SECTION_PARTS:
            _put_parts(shown, part, SECTION_PARTS[part], key=key)
            if part == "reference_plan":
                _show_references(execution.get(CONDITIONS) or [])
        elif part == TOP:
            shown = forms.parts_input(EXECUTION_TOP_PARTS, shown, key=f"{key}.top")
        elif part == CONDITIONS:
            _conditions_input(shown, execution.get(CONDITIONS), key=key)
        elif part == "requirements":
            forms.put(
                shown, "requirements", _requirements_input(execution.get("requirements"), key=key)
            )
        elif part in specs:
            protocol = _protocol_input(registry, specs[part], protocol, key=key)
    return shown, protocol


def _conditions_input(shown: dict[str, Any], conditions: Any, *, key: str) -> None:
    if not conditions:
        st.info(t("contract.no_conditions"))
        return
    shown[CONDITIONS] = [
        _condition_input(condition, number, key=f"{key}.{CONDITIONS}.{number}")
        for number, condition in enumerate(conditions, start=1)
    ]


def _show_references(conditions: list[Any]) -> None:
    screen = navigation.label_of("reference", "reference_r")
    st.caption(t("contract.references", title=screen))
    rows = []
    for condition in conditions:
        reference = (condition.get(REFERENCE) if isinstance(condition, dict) else None) or {}
        value = reference.get("value")
        rows.append(
            {
                t("reference.condition"): str(
                    condition.get("name") if isinstance(condition, dict) else None
                ),
                "r": t("contract.r_missing", title=screen) if value is None else number_text(value),
                t("reference.source"): str(reference.get("source", "—")),
            }
        )
    if rows:
        st.table(rows)


def _condition_input(condition: Any, number: int, *, key: str) -> Any:
    """Draw one condition and the model of its kind; the reference r stays as it is."""
    if not isinstance(condition, dict):
        st.error(t("contract.condition_invalid", number=number, value=repr(condition)))
        return condition
    with st.container(key=f"{forms.FIELD_PREFIX}{key}"):
        name = condition.get("name") or t("unnamed")
        st.markdown(f"**{t('contract.condition', number=number, name=name)}**")
        shown = forms.parts_input(CONDITION_PARTS, condition, key=key)
        model = condition.get(MODEL) or {}
        kind = forms.parts_input((CONDITION_KIND,), model, key=f"{key}.{MODEL}").get("kind")
        parts = CONDITION_MODEL_PARTS.get(kind, ())
        values = forms.parts_input(parts, model, key=f"{key}.{MODEL}.{kind}")
    if kind is None and not model:
        return shown  # an empty model stays as it is until a kind is chosen
    # Only the keys of the chosen kind stay: the registry refuses the keys of another kind.
    return {
        **shown,
        MODEL: {CONDITION_KIND.key: kind, **{part.key: values.get(part.key) for part in parts}},
    }


def _requirements_input(requirements: Any, *, key: str) -> dict[str, Any] | None:
    st.caption(t("contract.requirements_help"))
    original = requirements if isinstance(requirements, dict) else {}
    shown = forms.parts_input(REQUIREMENT_PARTS, original, key=f"{key}.requirements")
    for name in RATE_REQUIREMENTS:
        st.markdown(f"**{t(f'requirement.{name}')}**")
        _put_parts(shown, name, RATE_PARTS, key=f"{key}.requirements")
    return shown if shown or requirements is not None else None


def _protocol_input(
    registry: dict[str, Any], spec: FieldSpec, protocol: dict[str, Any], *, key: str
) -> dict[str, Any]:
    """Draw one protocol item; U26 is a grid of eligible methods by condition."""
    execution = registry[SECTION][EXECUTION] or {}
    conditions = [c for c in execution.get(CONDITIONS) or [] if c]
    key = f"{key}.{PROTOCOL}"
    if spec.key != EXPECTATIONS:
        return forms.section_input((_with_parts(spec, conditions),), protocol, key=key)
    rows = tuple(dict.fromkeys(comparison_set(registry)))
    names = (c.get("name") for c in conditions if isinstance(c.get("name"), str))
    grid = forms.grid_input(
        spec,
        protocol.get(spec.key),
        rows=rows,
        columns=tuple(dict.fromkeys(names)),
        key=f"{key}.{spec.key}",
    )
    forms.put(protocol, spec.key, grid)
    return protocol


def _with_parts(spec: FieldSpec, conditions: list[Any]) -> FieldSpec:
    if spec.key == ADVERSE:
        return replace(spec, parts=adverse_parts(conditions))
    return spec


def _condition_actions(
    study: study_session.Study, conditions: list[Any], *, disabled: bool
) -> None:
    st.subheader(t("contract.conditions_header"))
    if st.button(t("contract.add_condition"), disabled=disabled):
        position = len(conditions) + 1
        _write_conditions(
            study, [*conditions, new_condition()], t("contract.condition_added", number=position)
        )
    if not conditions:
        return
    position = st.selectbox(
        t("contract.condition_to_remove"),
        range(1, len(conditions) + 1),
        format_func=lambda n: f"{n}. {_condition_name(conditions[n - 1])}",
    )
    confirmed = st.checkbox(t("contract.confirm_remove"))
    if st.button(t("contract.remove_condition"), disabled=disabled or not confirmed):
        kept = [c for n, c in enumerate(conditions, start=1) if n != position]
        name = _condition_name(conditions[position - 1])
        _write_conditions(study, kept, t("contract.condition_removed", number=position, name=name))


def _condition_name(condition: Any) -> str:
    return (condition.get("name") if isinstance(condition, dict) else None) or t("unnamed")


def _put_parts(shown: dict[str, Any], name: str, parts: tuple[Part, ...], *, key: str) -> None:
    forms.put(shown, name, forms.parts_input(parts, shown.get(name), key=f"{key}.{name}"))


def _write_conditions(study: study_session.Study, conditions: list[Any], message: str) -> None:
    a3 = study.registry[SECTION]
    _write(study, {**a3, EXECUTION: {**(a3[EXECUTION] or {}), CONDITIONS: conditions}}, message)


def _save(study: study_session.Study, a3: dict[str, Any]) -> str | None:
    if not study_session.save_section(study, SECTION, a3):
        return None
    st.session_state[REVISION] = st.session_state.get(REVISION, 0) + 1
    return t("contract.saved", file=study.registry_path.name)


def _write(study: study_session.Study, a3: dict[str, Any], message: str) -> None:
    if _save(study, a3) is not None:
        study_session.flash(message)
