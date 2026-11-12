"""Collapsed summaries at the top of a sub-step: what the earlier sub-steps defined.

A summary is a compact "campo: valor" table inside a collapsed expander, so the person
keeps the context without leaving the sub-step. The values come from the saved registry
and the study folders; this module only formats them.
"""

from collections.abc import Callable, Iterable, Mapping
from html import escape
from typing import Any

import streamlit as st

from sandbox_aero.study.protocol_freeze import frozen_manifests
from sandbox_aero.study.protocol_registry import card_label, export_a3_config
from sandbox_aero.study.protocol_runs import (
    StudyFolders,
    completed_evaluations,
    completed_main_runs,
)
from sandbox_aero.study.protocol_schema import A1_FIELDS, CARD_FIELDS, FieldSpec
from sandbox_aero.study_app import forms, navigation, study_session
from sandbox_aero.study_app.formatting import joined, number
from sandbox_aero.study_app.i18n import t
from sandbox_aero.study_app.substeps import SubStep
from sandbox_aero.study_app.u_items_view import readable

TEXT_WIDTH = 160  # characters of one value in a summary row
SECTIONS = {"profile": ("a1", A1_FIELDS), "cards": ("a2", CARD_FIELDS)}
SELECTED_SHEET = "a2.selected"  # index of the sheet in edition (the cards screen sets it)
Row = tuple[str, str]


def show(step: SubStep, study: study_session.Study) -> None:
    """One collapsed expander per summary that the sub-step lists in the map."""
    for kind in step.summary:
        title, rows = SUMMARIES[kind](step, study)
        if rows:
            with st.expander(title, icon=":material/summarize:"):
                st.html(table(rows))


def table(rows: Iterable[Row]) -> str:
    """A two-column table: the bold name of the field, then its value."""
    body = "".join(
        f'<tr><th scope="row">{escape(name)}</th><td>{escape(value)}</td></tr>'
        for name, value in rows
    )
    return f'<table class="hs-summary">{body}</table>'


def selected_sheet(cards: list[Any]) -> int:
    """Index of the sheet in edition, inside the list."""
    return min(st.session_state.get(SELECTED_SHEET, 0), max(len(cards) - 1, 0))


def _earlier(step: SubStep, study: study_session.Study) -> tuple[str, list[Row]]:
    """Fields of the earlier sub-steps of the same screen, in the order of the map."""
    keys = [s.key for s in navigation.all_substeps() if s.screen == step.screen]
    earlier = [navigation.substep(key) for key in keys[: keys.index(step.key)]]
    ids = [part for s in earlier if s is not None for part in s.parts]
    section, specs = SECTIONS.get(step.screen, ("", ()))
    shown = [spec for spec in specs if spec.id in ids]
    numbers = [navigation.number(s.key) for s in earlier if s is not None]
    values: Mapping[str, Any] = study.registry.get(section) or {}
    owner = t(f"screen.{step.screen}")
    if step.screen == "cards":
        cards = values.get("metodos") or []
        if not cards:
            return "", []
        index = selected_sheet(cards)
        values = cards[index]
        owner = t("summary.sheet", name=card_label(values, index + 1))
    title = t("summary.earlier", owner=owner, steps=joined(numbers))
    rows = [(forms.field_label(spec), value_text(spec, values.get(spec.key))) for spec in shown]
    return title, rows


def _profile(step: SubStep, study: study_session.Study) -> tuple[str, list[Row]]:
    a1 = study.registry.get("a1") or {}
    rows = [(forms.field_label(spec), value_text(spec, a1.get(spec.key))) for spec in A1_FIELDS]
    return t("summary.title", what=t("document.a1")), rows


def _sheets(step: SubStep, study: study_session.Study) -> tuple[str, list[Row]]:
    cards = (study.registry.get("a2") or {}).get("metodos") or []
    specs = {spec.key: spec for spec in CARD_FIELDS}
    rows = []
    for position, card in enumerate(cards, start=1):
        identifier = card.get("identifier") or {}
        details = [
            forms.method_name(identifier.get("name") or t("summary.empty")),
            _option(specs["role"], card.get("role")),
            f"{forms.field_label(specs['eligible_for_a5'])}: "
            + _option(specs["eligible_for_a5"], card.get("eligible_for_a5")),
            _option(specs["compatibility"], card.get("compatibility")),
        ]
        rows.append((card_label(card, position), " · ".join(details)))
    return t("summary.title", what=t("document.a2")), rows


def _contract(step: SubStep, study: study_session.Study) -> tuple[str, list[Row]]:
    execution = (study.registry.get("a3") or {}).get("execucao") or {}
    scenario = execution.get("scenario") or {}
    conditions = [c for c in execution.get("conditions") or [] if isinstance(c, dict)]
    exported = export_a3_config(study.registry)
    rows = [
        (t("config.protocol_version"), _text(execution.get("protocol_version"))),
        (t("contract.section.scenario"), _text(scenario.get("label"))),
        (t("config.sampling_method"), _text(scenario.get("sampling_method"))),
        (
            t("contract.section.conditions"),
            "; ".join(_condition(c) for c in conditions) or t("common.none"),
        ),
        (t("config.count"), _text((execution.get("campaigns") or {}).get("count"))),
        (
            t("cards.comparison"),
            joined([m["label"] for m in exported["methods"]]) or t("common.none"),
        ),
    ]
    return t("summary.title", what=t("document.a3")), rows


def _campaign(step: SubStep, study: study_session.Study) -> tuple[str, list[Row]]:
    folders = StudyFolders(study.folder.absolute())
    manifests = frozen_manifests(folders.frozen_root)
    versions = [manifest["version"] for manifest in manifests.values()]
    rows = [
        (t("summary.frozen"), joined(versions) or t("common.none")),
        (
            t("summary.main_runs"),
            joined([p.name for p in completed_main_runs(folders)]) or t("common.none"),
        ),
        (
            t("summary.evaluations"),
            joined([p.name for p in completed_evaluations(folders)]) or t("common.none"),
        ),
    ]
    return t("summary.title", what=t("summary.campaign")), rows


def value_text(spec: FieldSpec, value: Any) -> str:
    """A saved value in words: parts by name, coded values by name, long text cut."""
    if value is None or value == "" or value == {}:
        return t("summary.empty")
    if isinstance(value, dict):
        names = {part.key: part for part in spec.parts}
        return "; ".join(
            f"{forms.part_label(names[key], owner=spec.id) if key in names else key}: "
            f"{_coded(item, bool(names.get(key) and names[key].choices))}"
            for key, item in value.items()
            if key in names or item is not None
        )
    return _coded(value, bool(spec.choices))


def _coded(value: Any, coded: bool) -> str:
    if value is None:
        return "—"
    if coded or isinstance(value, bool):
        return forms.option_label(value)
    return _cut(readable(value))


def _option(spec: FieldSpec, value: Any) -> str:
    return t("summary.empty") if value is None else forms.option_label(value)


def _condition(condition: Mapping[str, Any]) -> str:
    reference = (condition.get("reference") or {}).get("value")
    r = t("reference.no_r") if reference is None else f"r = {number(reference)}"
    return f"{condition.get('name') or t('unnamed')} ({r})"


def _text(value: Any) -> str:
    return t("summary.empty") if value is None else _cut(readable(value))


def _cut(text: str) -> str:
    return text if len(text) <= TEXT_WIDTH else f"{text[: TEXT_WIDTH - 1]}…"


SUMMARIES: dict[str, Callable[[SubStep, study_session.Study], tuple[str, list[Row]]]] = {
    "earlier": _earlier,
    "profile": _profile,
    "sheets": _sheets,
    "contract": _contract,
    "campaign": _campaign,
}
