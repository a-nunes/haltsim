"""Method sheets screen: the sheets of the methods (A2) and Gate 2.

The ``sheet_list`` panel lists the sheets, chooses the sheet in edition, reorders,
removes and includes sheets. A sub-step with A2 field ids shows those fields of the
sheet in edition; saving merges them into that sheet. The ``comparison_set`` panel shows
the comparison set of the export, and ``gate2`` the Gate. The method parameters, the
sheet pendings, the export and the Gate 2 rules come from the core.
"""

from dataclasses import replace
from typing import Any

import streamlit as st

from sandbox_aero.study.config import PROCEDURES
from sandbox_aero.study.protocol_gates import card_pendings
from sandbox_aero.study.protocol_registry import card_label, export_a3_config, new_card
from sandbox_aero.study.protocol_schema import CARD_FIELDS, parameter_parts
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
_SPECS = {spec.key: spec for spec in CARD_FIELDS}
_PARTS = {part.key: part for part in _SPECS[IDENTIFIER].parts}


def render(step: SubStep, study: study_session.Study) -> Draft | None:
    cards = study.registry[SECTION][CARDS]
    draft = None
    if SHEET_LIST in step.parts:
        st.caption(t("cards.markdown_help"))
        _show_cards(cards)
        if cards:
            _sheet_actions(study, cards)
        _add_card(study, cards)
    specs = forms.specs_of(CARD_FIELDS, step.parts)
    if specs:
        draft = _edit_card(study, cards, specs)
    if COMPARISON_SET in step.parts:
        _show_comparison_set(study.registry)
    if GATE_PANEL in step.parts:
        gate_panel.render_gate(study, GATE)
    return draft


def _show_cards(cards: list[dict[str, Any]]) -> None:
    if not cards:
        st.info(t("cards.none"))
        return
    rows = []
    for number, card in enumerate(cards, start=1):
        pendings = card_pendings(card, number)
        rows.append(
            {
                t("cards.number"): number,
                **_identity(card.get(IDENTIFIER) or {}),
                **_role_and_eligibility(card),
                forms.field_label(_SPECS["compatibility"]): _option(card.get("compatibility")),
                t("cards.state"): (
                    t("cards.pendings", count=len(pendings)) if pendings else t("cards.ok")
                ),
            }
        )
    st.table(rows)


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


def _sheet_actions(study: study_session.Study, cards: list[dict[str, Any]]) -> None:
    """Choose the sheet in edition; move it up or down, or remove it."""
    st.subheader(t("cards.editing"))
    index = _choose_sheet(cards)
    name = card_label(cards[index], index + 1)
    up, down, remove = st.columns(3, vertical_alignment="bottom")
    for column, label, step in ((up, t("cards.up"), -1), (down, t("cards.down"), 1)):
        target = index + step
        if column.button(label, disabled=not 0 <= target < len(cards)):
            order = cards.copy()
            order[index], order[target] = order[target], order[index]
            _write(study, order, target, t("cards.moved", name=name, position=target + 1))
    revision = st.session_state.get(REVISION, 0)
    confirmed = remove.checkbox(
        t("cards.confirm_remove", name=name), key=f"{SECTION}.{revision}.{index}.remove"
    )
    if remove.button(t("cards.remove"), disabled=not confirmed):
        kept = [*cards[:index], *cards[index + 1 :]]
        _write(study, kept, max(index - 1, 0), t("cards.removed", name=name))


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
        shown = _card_input(card, specs, key=key)

    def save() -> str | None:
        changed = [*cards[:index], shown, *cards[index + 1 :]]
        if not _save(study, changed, index):
            return None
        return t("cards.saved", name=name, file=study.registry_path.name)

    return Draft(shown != card, save)


def _card_input(card: dict[str, Any], specs: tuple[Any, ...], *, key: str) -> dict[str, Any]:
    """Draw ``specs``; the method of A2.01 (on screen or saved) gives the A2.04 parameters."""
    shown = dict(card)
    for spec in specs:
        if spec.key != PARAMETERS:
            shown = forms.section_input((spec,), shown, key=key)
            continue
        identifier = shown.get(IDENTIFIER)
        method = identifier.get("name") if isinstance(identifier, dict) else None
        known = method in PROCEDURES
        parts = parameter_parts(method) if known else ()
        shown = forms.section_input((replace(spec, parts=parts),), shown, key=key)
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
