"""T2 cards screen: method cards (A2) and Gate 2.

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
from sandbox_aero.study_app import forms, gate_panel, study_session

TITLE = "T2 Cartões"
SECTION = "a2"
GATE = 2
CARDS = "metodos"
IDENTIFIER, PARAMETERS = "identifier", "parameters"
# Screen state: the card in edition, and a revision that each write bumps, so the card
# widgets start again from the registry on disk.
SELECTED, REVISION = "a2.selected", "a2.revision"
_SPECS = {spec.key: spec for spec in CARD_FIELDS}
_PARTS = {part.key: part.label for part in _SPECS[IDENTIFIER].parts}
NO_ANSWER = "sem resposta"


def render() -> None:
    st.title(TITLE)
    study_session.show_flash()
    study = study_session.open_study()
    if study is None:
        return
    st.write(
        "Inclua um cartão por método (A2, v0.3 §5.2). Salve, confira o Gate 2 e peça a "
        "aprovação de uma pessoa."
    )
    st.caption(
        "Um campo descritivo aceita o texto ou a referência a um Markdown, por exemplo "
        "metodology/cenario-01-combustivel/a2-candidatos.md, §4 (decisão D4)."
    )
    cards = study.registry[SECTION][CARDS]
    _show_cards(cards)
    unsaved = _edit_card(study, cards) if cards else False
    _add_card(study, cards, disabled=unsaved)
    _show_comparison_set(study.registry)
    gate_panel.render_gate(study, GATE, unsaved=unsaved)


def _show_cards(cards: list[dict[str, Any]]) -> None:
    st.header("Cartões")
    if not cards:
        st.info("O estudo não tem cartões. Inclua o primeiro cartão abaixo.")
        return
    rows = []
    for number, card in enumerate(cards, start=1):
        pendings = card_pendings(card, number)
        rows.append(
            {
                "Nº": number,
                **_identity(card.get(IDENTIFIER) or {}),
                **_role_and_eligibility(card),
                _SPECS["compatibility"].label: card.get("compatibility"),
                "Estado": f"{len(pendings)} pendência(s)" if pendings else "ok",
            }
        )
    st.table(rows)


def _edit_card(study: study_session.Study, cards: list[dict[str, Any]]) -> bool:
    """Draw the chosen card and its actions; return True when it has unsaved changes."""
    st.header("Cartão em edição")
    revision = st.session_state.get(REVISION, 0)
    index = st.selectbox(
        "Cartão",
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
    if save.button("Salvar", type="primary"):
        changed = [*cards[:index], shown, *cards[index + 1 :]]
        _write(study, changed, index, f"Cartão {name} salvo em {study.registry_path}.")
    for column, label, step in ((up, "Subir", -1), (down, "Descer", 1)):
        target = index + step
        if column.button(label, disabled=unsaved or not 0 <= target < len(cards)):
            order = cards.copy()
            order[index], order[target] = order[target], order[index]
            _write(study, order, target, f"Cartão {name} movido para a posição {target + 1}.")
    confirmed = remove.checkbox(f"Confirmo a remoção do cartão {name}", key=f"{key}.remove")
    if remove.button("Remover cartão", disabled=not confirmed):
        kept = [*cards[:index], *cards[index + 1 :]]
        _write(study, kept, max(index - 1, 0), f"Cartão {name} removido.")
    return unsaved


def _card_input(card: dict[str, Any], *, key: str) -> dict[str, Any]:
    """Draw the 18 fields; the method shown in A2.01 gives the parameters of A2.08."""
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
        st.warning(
            f"{', '.join(extra)}: não são parâmetros editáveis de {method}. Eles saem do "
            "cartão ao salvar."
        )
    return {**shown, PARAMETERS: {k: v for k, v in parameters.items() if k in names}}


def _add_card(study: study_session.Study, cards: list[dict[str, Any]], *, disabled: bool) -> None:
    st.header("Incluir cartão")
    method = st.selectbox("Método do cartão novo", tuple(PROCEDURES))
    if st.button("Incluir cartão", disabled=disabled):
        card = {**new_card(), IDENTIFIER: {"name": method, "label": None}}
        number = len(cards) + 1
        _write(study, [*cards, card], number - 1, f"Cartão {number} incluído: {method}.")


def _show_comparison_set(registry: dict[str, Any]) -> None:
    """Methods and excluded methods of the A3 export (context §5.3)."""
    st.header("Conjunto de comparação")
    exported = export_a3_config(registry)
    st.caption(
        "Rodam na campanha (methods), na ordem dos cartões. Os elegíveis ao A5 recebem a "
        "declaração A5; os baselines e os não elegíveis ficam só no A4."
    )
    methods = [{**_identity(item), **_role_and_eligibility(item)} for item in exported["methods"]]
    _table(methods, "Nenhum método roda.")
    st.caption("Excluídos (excluded_methods): não rodam. O motivo é a justificativa do A2.16.")
    excluded = [
        {**_identity(item), "Motivo": item["reason"]} for item in exported["excluded_methods"]
    ]
    _table(excluded, "Nenhum método excluído.")


def _identity(identifier: dict[str, Any]) -> dict[str, Any]:
    return {_PARTS["label"]: identifier.get("label"), _PARTS["name"]: identifier.get("name")}


def _role_and_eligibility(item: dict[str, Any]) -> dict[str, Any]:
    eligible = forms.BOOLEAN_LABELS.get(item.get("eligible_for_a5"), NO_ANSWER)
    return {_SPECS["role"].label: item.get("role"), _SPECS["eligible_for_a5"].label: eligible}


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
