"""Method sheets screen: the sheets of the methods (A2) and Gate 2.

The screen lists, includes, edits, reorders and removes cards, and shows the comparison
set of the export. The method parameters, the card pendings, the export and the Gate 2
rules come from the core.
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

KEY = "cards"
SECTION = "a2"
GATE = 2
CARDS = "metodos"
IDENTIFIER, PARAMETERS = "identifier", "parameters"
# Screen state: the card in edition, and a revision that each write bumps, so the card
# widgets start again from the registry on disk.
SELECTED, REVISION = "a2.selected", "a2.revision"
_SPECS = {spec.key: spec for spec in CARD_FIELDS}
_PARTS = {part.key: part for part in _SPECS[IDENTIFIER].parts}


def render() -> None:
    st.title(navigation.title(KEY))
    study_session.show_flash()
    study = study_session.open_study()
    if study is None:
        return
    st.write(t("cards.intro"))
    st.caption(t("cards.markdown_help"))
    cards = study.registry[SECTION][CARDS]
    _show_cards(cards)
    unsaved = _edit_card(study, cards) if cards else False
    navigation.report_unsaved(unsaved)
    _add_card(study, cards, disabled=unsaved)
    _show_comparison_set(study.registry)
    gate_panel.render_gate(study, GATE, unsaved=unsaved)


def _show_cards(cards: list[dict[str, Any]]) -> None:
    st.header(t("cards.list"))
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


def _edit_card(study: study_session.Study, cards: list[dict[str, Any]]) -> bool:
    """Draw the chosen card and its actions; return True when it has unsaved changes."""
    st.header(t("cards.editing"))
    revision = st.session_state.get(REVISION, 0)
    index = st.selectbox(
        t("cards.card"),
        range(len(cards)),
        index=min(st.session_state.get(SELECTED, 0), len(cards) - 1),
        format_func=lambda i: f"{i + 1}. {card_label(cards[i], i + 1)}",
        key=f"{SECTION}.card.{revision}",
    )
    card, name = cards[index], card_label(cards[index], index + 1)
    key = f"{SECTION}.{revision}.{index}"
    shown = _card_input(card, key=key)
    unsaved = shown != card
    save, up, down, remove = st.columns(4)
    if save.button(t("common.save"), type="primary"):
        changed = [*cards[:index], shown, *cards[index + 1 :]]
        _write(study, changed, index, t("cards.saved", name=name, file=study.registry_path.name))
    for column, label, step in ((up, t("cards.up"), -1), (down, t("cards.down"), 1)):
        target = index + step
        if column.button(label, disabled=unsaved or not 0 <= target < len(cards)):
            order = cards.copy()
            order[index], order[target] = order[target], order[index]
            _write(study, order, target, t("cards.moved", name=name, position=target + 1))
    confirmed = remove.checkbox(t("cards.confirm_remove", name=name), key=f"{key}.remove")
    if remove.button(t("cards.remove"), disabled=not confirmed):
        kept = [*cards[:index], *cards[index + 1 :]]
        _write(study, kept, max(index - 1, 0), t("cards.removed", name=name))
    return unsaved


def _card_input(card: dict[str, Any], *, key: str) -> dict[str, Any]:
    """Draw the 10 fields; the method shown in A2.01 gives the parameters of A2.04."""
    shown = forms.section_input((_SPECS[IDENTIFIER],), card, key=key)
    identifier = shown.get(IDENTIFIER)
    method = identifier.get("name") if isinstance(identifier, dict) else None
    known = method in PROCEDURES
    parts = parameter_parts(method) if known else ()
    rest = tuple(
        replace(spec, parts=parts) if spec.key == PARAMETERS else spec
        for spec in CARD_FIELDS
        if spec.key != IDENTIFIER
    )
    shown = forms.section_input(rest, shown, key=key)
    parameters = shown.get(PARAMETERS)
    if not known or not isinstance(parameters, dict):
        return shown
    names = {part.key for part in parts}
    # A key of another method (A2.01 changed) or a derived one cannot be edited here.
    if extra := sorted(set(parameters) - names):
        st.warning(t("cards.extra_parameters", keys=", ".join(extra), method=method))
    return {**shown, PARAMETERS: {k: v for k, v in parameters.items() if k in names}}


def _add_card(study: study_session.Study, cards: list[dict[str, Any]], *, disabled: bool) -> None:
    st.header(t("cards.add_header"))
    method = st.selectbox(t("cards.new_method"), tuple(PROCEDURES), format_func=forms.option_label)
    if st.button(t("cards.add"), disabled=disabled):
        card = {**new_card(), IDENTIFIER: {"name": method, "label": None}}
        number = len(cards) + 1
        name = forms.method_name(method)
        _write(study, [*cards, card], number - 1, t("cards.added", number=number, method=name))


def _show_comparison_set(registry: dict[str, Any]) -> None:
    """Methods and excluded methods of the A3 export (context §5.3)."""
    st.header(t("cards.comparison"))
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


def _write(
    study: study_session.Study, cards: list[dict[str, Any]], selected: int, message: str
) -> None:
    if study_session.save_section(study, SECTION, {**study.registry[SECTION], CARDS: cards}):
        st.session_state[SELECTED] = selected
        st.session_state[REVISION] = st.session_state.get(REVISION, 0) + 1
        study_session.flash(message)
