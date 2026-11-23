"""Method sheets screen: the sheets of the methods (A2) and Gate 2.

The ``sheet_list`` panel lists the sheets, one row each: its name and state, then an
edit button, up and down arrows and a red remove button. A removal asks for a
confirmation in a dialog. A sub-step with A2 field ids shows those fields of the sheet in
edition; saving merges them into that sheet. The ``comparison_set`` panel shows the
comparison set of the export, and ``gate2`` the Gate. The method parameters, the sheet
pendings, the required fields, the export and the Gate 2 rules come from the core.
"""

from dataclasses import replace
from typing import Any

import streamlit as st

from sandbox_aero.study.config import PROCEDURES
from sandbox_aero.study.protocol_gates import card_pendings, required_fields
from sandbox_aero.study.protocol_registry import card_label, export_a3_config, new_card
from sandbox_aero.study.protocol_schema import CARD_FIELDS, Artifact, parameter_parts
from sandbox_aero.study_app import forms, gate_panel, navigation, study_session
from sandbox_aero.study_app.i18n import t
from sandbox_aero.study_app.navigation import Draft
from sandbox_aero.study_app.substeps import SubStep
from sandbox_aero.study_app.summaries import SELECTED_SHEET, selected_sheet

KEY = "cards"
SECTION = "a2"
GATE = 2
CARDS = "metodos"
IDENTIFIER, PARAMETERS = "identifier", "parameters"
SHEET_LIST, COMPARISON_SET, GATE_PANEL = "sheet_list", "comparison_set", "gate2"
# Screen state: the sheet in edition, and a revision that each write bumps, so the sheet
# widgets start again from the registry on disk.
SELECTED, REVISION = SELECTED_SHEET, "a2.revision"
REMOVING = "a2.removing"  # index of the sheet whose removal waits for a confirmation
_SPECS = {spec.key: spec for spec in CARD_FIELDS}
_PARTS = {part.key: part for part in _SPECS[IDENTIFIER].parts}
IDENTIFIER_ID = _SPECS[IDENTIFIER].id
ELIGIBLE = "eligible_for_a5"


def render(step: SubStep, study: study_session.Study) -> Draft | None:
    cards = study.registry[SECTION][CARDS]
    draft = None
    if SHEET_LIST in step.parts:
        st.caption(t("cards.markdown_help"))
        _sheet_list(study, cards)
        _add_card(study, cards)
    specs = forms.specs_of(CARD_FIELDS, step.parts)
    if specs:
        draft = _edit_card(study, cards, specs)
    if COMPARISON_SET in step.parts:
        _show_comparison_set(study.registry)
    if GATE_PANEL in step.parts:
        gate_panel.render_gate(study, GATE)
    return draft


def _sheet_list(study: study_session.Study, cards: list[dict[str, Any]]) -> None:
    """One row per sheet: name and state, then edit, up, down and remove."""
    if not cards:
        st.info(t("cards.none"))
        return
    for index, card in enumerate(cards):
        number = index + 1
        name = card_label(card, number)
        with st.container(border=True, key=f"hs-sheet-{number}"):
            text, actions = st.columns((3, 2), vertical_alignment="center")
            method = (card.get(IDENTIFIER) or {}).get("name")
            shown = forms.method_name(method) if method else t("cards.no_method")
            text.markdown(f"**{number}. {name}** · {shown}")
            text.caption(_sheet_facts(card, number))
            with actions.container(
                horizontal=True, horizontal_alignment="right", vertical_alignment="center"
            ):
                _sheet_buttons(study, cards, index, name)


def _sheet_facts(card: dict[str, Any], number: int) -> str:
    pendings = card_pendings(card, number)
    facts = [
        *(f"{name}: {value}" for name, value in _role_and_eligibility(card).items()),
        f"{forms.field_label(_SPECS['compatibility'])}: "
        f"{_option(card.get('compatibility')) or t('cards.no_answer')}",
        t("cards.pendings", count=len(pendings)) if pendings else t("cards.no_pendings"),
    ]
    return " · ".join(facts)


def _sheet_buttons(
    study: study_session.Study, cards: list[dict[str, Any]], index: int, name: str
) -> None:
    number = index + 1
    st.button(
        t("cards.edit"),
        key=f"cards.edit.{number}",
        icon=":material/edit:",
        help=t("cards.edit_help", name=name, title=navigation.label(_edit_step())),
        on_click=_edit,
        args=(index,),
    )
    for direction, step, icon in (("up", -1, "arrow_upward"), ("down", 1, "arrow_downward")):
        target = index + step
        with st.container(key=f"hs-icon-{direction}-{number}", width="content"):
            clicked = st.button(
                t(f"cards.move_{direction}", name=name),
                key=f"cards.{direction}.{number}",
                icon=f":material/{icon}:",
                help=t(f"cards.move_{direction}", name=name),
                disabled=not 0 <= target < len(cards),
            )
        if clicked:
            order = cards.copy()
            order[index], order[target] = order[target], order[index]
            _write(study, order, target, t("cards.moved", name=name, position=target + 1))
    with st.container(key=f"hs-danger-remove-{number}", width="content"):
        st.button(
            t("cards.remove"),
            key=f"cards.remove.{number}",
            icon=":material/delete:",
            on_click=_ask_removal,
            args=(index,),
        )
    if st.session_state.get(REMOVING) == index:
        dialog = st.dialog(t("cards.remove_title"), on_dismiss=_cancel_removal)
        dialog(_confirm_remove)(study, cards, index, name)


def _ask_removal(index: int) -> None:
    st.session_state[REMOVING] = index


def _cancel_removal() -> None:
    st.session_state.pop(REMOVING, None)


def _confirm_remove(
    study: study_session.Study, cards: list[dict[str, Any]], index: int, name: str
) -> None:
    """The dialog of a removal: the question, then Cancelar and the red Remover.

    The sheet asked for removal stays in the session until the answer, so the dialog
    survives a rerun; closing it is the same as Cancelar.
    """
    st.write(t("cards.remove_question", name=name))
    with st.container(horizontal=True, horizontal_alignment="right"):
        if st.button(t("common.cancel"), key="cards.remove.cancel", on_click=_cancel_removal):
            st.rerun()
        with st.container(key="hs-danger-confirm"):
            st.button(
                t("cards.remove_confirm"),
                key="cards.remove.confirm",
                on_click=_remove,
                args=(study, cards, index, name),
            )


def _remove(study: study_session.Study, cards: list[dict[str, Any]], index: int, name: str) -> None:
    """Callback of Remover: save the sheets without this one; the next run shows it."""
    _cancel_removal()
    kept = [*cards[:index], *cards[index + 1 :]]
    if _save(study, kept, max(index - 1, 0)):
        study_session.keep_flash(t("cards.removed", name=name))


def _edit_step() -> str:
    return navigation.holding(KEY, IDENTIFIER_ID)


def _edit(index: int) -> None:
    st.session_state[SELECTED] = index
    navigation.go_to(_edit_step())


def _choose_sheet(cards: list[dict[str, Any]]) -> int:
    """Selector of the sheet in edition; a change reaches the summary of the same run."""
    widget = f"{SECTION}.card.{st.session_state.get(REVISION, 0)}"

    def chosen() -> None:
        st.session_state[SELECTED] = st.session_state[widget]

    return st.selectbox(
        t("cards.card"),
        range(len(cards)),
        index=selected_sheet(cards),
        format_func=lambda i: f"{i + 1}. {card_label(cards[i], i + 1)}",
        key=widget,
        on_change=chosen,
    )


def _edit_card(
    study: study_session.Study, cards: list[dict[str, Any]], specs: tuple[Any, ...]
) -> Draft | None:
    """Draw the fields ``specs`` of the sheet in edition; return its edits."""
    if not cards:
        st.info(t("cards.none_here", title=navigation.label_of(KEY, SHEET_LIST)))
        return None
    index = _choose_sheet(cards)
    card, name = cards[index], card_label(cards[index], index + 1)
    key = f"{SECTION}.{st.session_state.get(REVISION, 0)}.{index}"
    with forms.form_card():
        forms.required_note()
        shown = _card_input(card, specs, key=key, required=_required(card, key))

    def save() -> str | None:
        changed = [*cards[:index], shown, *cards[index + 1 :]]
        if not _save(study, changed, index):
            return None
        return t("cards.saved", name=name, file=study.registry_path.name)

    return Draft(shown != card, save)


def _required(card: dict[str, Any], key: str) -> frozenset[str]:
    """Required fields of the sheet, with the eligibility as shown on screen."""
    current = dict(card)
    widget = f"{key}.{ELIGIBLE}"
    if widget in st.session_state:
        current[ELIGIBLE] = st.session_state[widget]
    return required_fields(Artifact.A2, current)


def _card_input(
    card: dict[str, Any], specs: tuple[Any, ...], *, key: str, required: frozenset[str]
) -> dict[str, Any]:
    """Draw ``specs``; the method of A2.01 (on screen or saved) gives the A2.04 parameters."""
    shown = dict(card)
    for spec in specs:
        if spec.key != PARAMETERS:
            shown = forms.section_input((spec,), shown, key=key, required=required)
            continue
        identifier = shown.get(IDENTIFIER)
        method = identifier.get("name") if isinstance(identifier, dict) else None
        known = method in PROCEDURES
        parts = parameter_parts(method) if known else ()
        shown = forms.section_input(
            (replace(spec, parts=parts),), shown, key=key, required=required
        )
        parameters = shown.get(PARAMETERS)
        if not known or not isinstance(parameters, dict):
            continue
        names = {part.key for part in parts}
        # A key of another method (A2.01 changed) or a derived one cannot be edited here.
        if extra := sorted(set(parameters) - names):
            st.warning(t("cards.extra_parameters", keys=", ".join(extra), method=method))
        shown = {**shown, PARAMETERS: {k: v for k, v in parameters.items() if k in names}}
    return shown


def _add_card(study: study_session.Study, cards: list[dict[str, Any]]) -> None:
    st.subheader(t("cards.add_header"))
    method = st.selectbox(t("cards.new_method"), tuple(PROCEDURES), format_func=forms.option_label)
    if st.button(t("cards.add")):
        card = {**new_card(), IDENTIFIER: {"name": method, "label": None}}
        number = len(cards) + 1
        name = forms.method_name(method)
        _write(study, [*cards, card], number - 1, t("cards.added", number=number, method=name))


def _show_comparison_set(registry: dict[str, Any]) -> None:
    """Methods and excluded methods of the A3 export (context §5.3)."""
    st.subheader(t("cards.comparison"))
    exported = export_a3_config(registry)
    st.caption(t("cards.comparison_help"))
    methods = [{**_identity(item), **_role_and_eligibility(item)} for item in exported["methods"]]
    _table(methods, t("cards.no_methods"))
    st.caption(t("cards.excluded_help"))
    excluded = [
        {**_identity(item), t("cards.reason"): item["reason"]}
        for item in exported["excluded_methods"]
    ]
    _table(excluded, t("cards.no_excluded"))


def _identity(identifier: dict[str, Any]) -> dict[str, Any]:
    owner = _SPECS[IDENTIFIER].id
    method = identifier.get("name")
    return {
        forms.part_label(_PARTS["label"], owner=owner): identifier.get("label"),
        forms.part_label(_PARTS["name"], owner=owner): (
            None if method is None else forms.method_name(method)
        ),
    }


def _role_and_eligibility(item: dict[str, Any]) -> dict[str, Any]:
    eligible = item.get("eligible_for_a5")
    eligible = forms.yes_no(eligible) if isinstance(eligible, bool) else t("cards.no_answer")
    return {
        forms.field_label(_SPECS["role"]): _option(item.get("role")),
        forms.field_label(_SPECS["eligible_for_a5"]): eligible,
    }


def _option(value: Any) -> Any:
    """A coded value by its name; an absent value stays empty."""
    return None if value is None else forms.option_label(value)


def _table(rows: list[dict[str, Any]], empty: str) -> None:
    if rows:
        st.table(rows)
    else:
        st.write(empty)


def _save(study: study_session.Study, cards: list[dict[str, Any]], selected: int) -> bool:
    if not study_session.save_section(study, SECTION, {**study.registry[SECTION], CARDS: cards}):
        return False
    st.session_state[SELECTED] = selected
    st.session_state[REVISION] = st.session_state.get(REVISION, 0) + 1
    return True


def _write(
    study: study_session.Study, cards: list[dict[str, Any]], selected: int, message: str
) -> None:
    if _save(study, cards, selected):
        study_session.flash(message)
