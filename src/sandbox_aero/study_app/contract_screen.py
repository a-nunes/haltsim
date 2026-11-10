"""Contract screen: execution configuration and contract items of the evidence contract (A3).

The person edits ``a3.execucao`` (the ``study-*`` configuration) and ``a3.protocolo``
(the A3 items that the configuration does not keep). The fields, the comparison set,
the derived values and the checks come from the core. The reference r and the check
and approval of Gate 3 are on T4.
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
    U_ITEMS,
    FieldSpec,
    Part,
    Source,
    adverse_parts,
)
from sandbox_aero.study_app import (
    forms,
    gate_panel,
    navigation,
    reference_screen,
    study_session,
    u_items_view,
)
from sandbox_aero.study_app.formatting import number as number_text
from sandbox_aero.study_app.i18n import t

KEY = "contract"
SECTION = "a3"
EXECUTION, PROTOCOL = "execucao", "protocolo"
CONDITIONS, MODEL, REFERENCE = "conditions", "model", "reference"
SEEDS, EXPECTATIONS = "used_seed_purposes", "prior_expectations"
# Protocol field whose parts come from the registry.
ADVERSE = "adverse_assumptions"
# Screen state: a revision that each write bumps, so the widgets start again from disk.
REVISION = "a3.revision"
_PROTOCOL = {spec.key: spec for spec in PROTOCOL_FIELDS}


def render() -> None:
    st.title(navigation.title(KEY))
    study_session.show_flash()
    study = study_session.open_study()
    if study is None:
        return
    st.write(t("contract.intro", title=navigation.title(reference_screen.KEY)))
    saved = study.registry[SECTION]
    key = f"{SECTION}.{st.session_state.get(REVISION, 0)}"
    execution = saved[EXECUTION] or {}
    st.header(t("contract.content_header"))
    shown_execution, protocol = _execution_input(execution, saved[PROTOCOL] or {}, key=key)
    protocol = _protocol_input(study.registry, protocol, key=key)
    shown = {**saved, EXECUTION: shown_execution, PROTOCOL: protocol}
    unsaved = shown != saved
    navigation.report_unsaved(unsaved)
    if unsaved:
        st.warning(t("contract.unsaved"))
    if st.button(t("common.save"), type="primary"):
        _write(study, shown, t("contract.saved", file=study.registry_path.name))
    _condition_actions(study, execution.get(CONDITIONS) or [], disabled=unsaved)
    u_items_view.show_derived_values(study.registry)
    u_items_view.show_u_items(study.registry)
    st.header(t("precheck.header"))
    st.caption(t("precheck.help", title=navigation.title(reference_screen.KEY)))
    if st.button(t("precheck.button")):
        gate_panel.show_pendings(precheck_gate3(study.registry), t("precheck.subject"))


def _execution_input(
    execution: dict[str, Any], protocol: dict[str, Any], *, key: str
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Draw the sections of the execution configuration; U08 sits with the seeds."""
    shown = dict(execution)
    with st.expander(_title("scenario")):
        _put_parts(shown, "scenario", SCENARIO_PARTS, key=key)
    with st.expander(_title("reference_plan")):
        _put_parts(shown, "reference_plan", REFERENCE_PLAN_PARTS, key=key)
        _show_references(execution.get(CONDITIONS) or [])
    with st.expander(_title(CONDITIONS)):
        conditions = execution.get(CONDITIONS)
        if not conditions:
            st.info(t("contract.no_conditions"))
        else:
            shown[CONDITIONS] = [
                _condition_input(condition, number, key=f"{key}.{CONDITIONS}.{number}")
                for number, condition in enumerate(conditions, start=1)
            ]
    with st.expander(_title("requirements")):
        forms.put(
            shown, "requirements", _requirements_input(execution.get("requirements"), key=key)
        )
    with st.expander(_title("campaigns")):
        shown = forms.parts_input(EXECUTION_TOP_PARTS, shown, key=f"{key}.top")
        _put_parts(shown, "campaigns", CAMPAIGN_PARTS, key=key)
        protocol = forms.section_input((_PROTOCOL[SEEDS],), protocol, key=f"{key}.{PROTOCOL}")
    return shown, protocol


def _show_references(conditions: list[Any]) -> None:
    screen = navigation.title(reference_screen.KEY)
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
    with st.container(border=True):
        st.subheader(
            t("contract.condition", number=number, name=condition.get("name") or t("unnamed"))
        )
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
    registry: dict[str, Any], protocol: dict[str, Any], *, key: str
) -> dict[str, Any]:
    """Draw the protocol items; U26 is a grid of eligible methods by condition."""
    conditions = [c for c in (registry[SECTION][EXECUTION] or {}).get(CONDITIONS) or [] if c]
    key = f"{key}.{PROTOCOL}"
    with st.expander(t("contract.items")):
        st.caption(t("contract.items_help", section=t("contract.section.campaigns")))
        for spec in PROTOCOL_FIELDS:
            if spec.key == EXPECTATIONS:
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
            elif spec.key != SEEDS:
                protocol = forms.section_input((_with_parts(spec, conditions),), protocol, key=key)
    return protocol


def _with_parts(spec: FieldSpec, conditions: list[Any]) -> FieldSpec:
    if spec.key == ADVERSE:
        return replace(spec, parts=adverse_parts(conditions))
    return spec


def _condition_actions(
    study: study_session.Study, conditions: list[Any], *, disabled: bool
) -> None:
    st.header(t("contract.conditions_header"))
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


def _title(name: str) -> str:
    """Section name, its configuration key and the A3 items that the key ``name`` feeds."""
    items = [
        item.id
        for item in U_ITEMS
        for source in item.sources
        if source.kind is Source.EXECUTION
        and any(where.split(".")[0].removesuffix("[]") == name for where in source.where)
    ]
    label = t(f"contract.section.{name}")
    return f"{label} ({name}) · {', '.join(dict.fromkeys(items))}"


def _put_parts(shown: dict[str, Any], name: str, parts: tuple[Part, ...], *, key: str) -> None:
    forms.put(shown, name, forms.parts_input(parts, shown.get(name), key=f"{key}.{name}"))


def _write_conditions(study: study_session.Study, conditions: list[Any], message: str) -> None:
    a3 = study.registry[SECTION]
    _write(study, {**a3, EXECUTION: {**(a3[EXECUTION] or {}), CONDITIONS: conditions}}, message)


def _write(study: study_session.Study, a3: dict[str, Any], message: str) -> None:
    if study_session.save_section(study, SECTION, a3):
        st.session_state[REVISION] = st.session_state.get(REVISION, 0) + 1
        study_session.flash(message)
