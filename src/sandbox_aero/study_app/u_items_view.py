"""Views of the evidence contract (A3): derived values and the contract items U01–U28.

Both views read the saved registry. The values, the sources and the pendings come from
the core; this module only formats them. An incomplete execution configuration shows
what is missing and the sub-step that holds it, never a technical error.
"""

import re
from collections.abc import Mapping
from typing import Any

import streamlit as st

from sandbox_aero.study.execution_completeness import setting_gaps
from sandbox_aero.study.protocol_derived import derived_values
from sandbox_aero.study.protocol_gates import CONFIG_ERRORS, check_gate3
from sandbox_aero.study.protocol_registry import item_values
from sandbox_aero.study.protocol_schema import U_ITEMS, Source, UItem
from sandbox_aero.study_app.formatting import number
from sandbox_aero.study_app.forms import yes_no
from sandbox_aero.study_app.gate_panel import pending_text
from sandbox_aero.study_app.i18n import schema_text, t
from sandbox_aero.study_app.setting_texts import show_gaps_by_step

TEXT_WIDTH = 140  # characters of one text inside a value of the U01–U28 table
SHORT_HASH = 12  # hex digits of a SHA-256 inside a value
SEED = "seed"  # a key with a seed: its integer shows without thousands separators
_SHA256 = re.compile(r"[0-9a-f]{64}")
# Sources without a value in the registry: the table shows the kind of source instead.
FIXED_SOURCES = (Source.CODE_RULE, Source.FREEZE)
# The campaign count rule takes about 0.3 s; the cache keeps each rerun of the screen fast.
_derived_values = st.cache_data(show_spinner=False)(derived_values)


def show_derived_values(registry: Mapping[str, Any]) -> None:
    st.header(t("derived.header"))
    st.caption(t("derived.help"))
    gaps = setting_gaps((registry.get("a3") or {}).get("execucao"))
    if gaps:
        st.warning(t("derived.incomplete"), icon=":material/info:")
        show_gaps_by_step(gaps, screen="derived")
        return
    try:
        values = _derived_values(registry)
    except CONFIG_ERRORS:
        st.warning(t("derived.refused"), icon=":material/info:")  # the pre-check names it
        return
    st.table(
        [
            {
                t("column.item"): value.item,
                t("column.value"): _text(value.value),
                t("column.name"): value.name,
                t("derived.rule"): value.rule,
                t("derived.inputs"): "; ".join(
                    f"{k} = {_text(v)}" for k, v in value.inputs.items()
                ),
            }
            for value in values
        ]
    )


def show_u_items(registry: Mapping[str, Any]) -> None:
    st.header(t("items.header"))
    st.caption(t("items.help"))
    pendings: dict[str, list[str]] = {}
    for pending in check_gate3(registry):
        pendings.setdefault(pending.item, []).append(pending_text(pending))
    if pendings.get("A3"):
        st.warning(t("items.incomplete"), icon=":material/info:")
    st.table(
        [
            {
                t("column.item"): item.id,
                t("column.name"): schema_text(f"item.{item.id}", item.label),
                t("items.source"): " | ".join(
                    f"{_source(source.kind)}: {', '.join(source.where)}" for source in item.sources
                ),
                t("items.current"): _current(item, item_values(registry, item)),
                t("gate.column.pendings"): " ".join(pendings.get(item.id, ()))
                or t("items.no_pending"),
            }
            for item in U_ITEMS
        ]
    )


def _current(item: UItem, values: dict[str, Any]) -> str:
    if values:
        return " | ".join(f"{where} = {readable(value, where)}" for where, value in values.items())
    if all(source.kind in FIXED_SOURCES for source in item.sources):
        return " | ".join(_source(source.kind) for source in item.sources)
    return t("items.to_fill")


def readable(value: Any, key: str = "") -> str:
    """A registry value as words and numbers, not JSON.

    A mapping shows "key: value" pairs, a list goes in brackets, and a semicolon separates
    the items, because the comma is the decimal mark in Portuguese. A seed shows without
    thousands separators; a SHA-256 and a long text are shortened.
    """
    if isinstance(value, dict):
        if not value:
            return t("common.none")
        return "; ".join(f"{name}: {_nested(item, name)}" for name, item in value.items())
    if isinstance(value, list):
        return f"[{'; '.join(_nested(item, key) for item in value)}]"
    if value is None:
        return "—"
    if isinstance(value, int) and not isinstance(value, bool) and SEED in key:
        return str(value)
    if isinstance(value, str):
        if _SHA256.fullmatch(value):
            return f"{value[:SHORT_HASH]}…"
        return value if len(value) <= TEXT_WIDTH else f"{value[: TEXT_WIDTH - 1]}…"
    return _text(value)


def _nested(value: Any, key: str) -> str:
    """A value inside another one; a mapping goes in parentheses."""
    return (
        f"({readable(value, key)})" if isinstance(value, dict) and value else readable(value, key)
    )


def _source(kind: Source) -> str:
    """Kind of source of a contract item, in the session language."""
    return t(f"source.{kind.name}")


def _text(value: Any) -> str:
    if isinstance(value, bool):
        return yes_no(value)
    if isinstance(value, int | float):
        return number(value)
    if isinstance(value, tuple | list):
        return ", ".join(map(_text, value)) or t("common.none")
    return str(value)
