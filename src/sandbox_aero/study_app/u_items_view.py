"""Views of the evidence contract (A3): derived values and the contract items U01–U28.

Both views read the saved registry. The values, the sources and the pendings come from
the core; this module only formats them.
"""

import json
from collections.abc import Mapping
from typing import Any

import streamlit as st

from sandbox_aero.study.protocol_derived import derived_values
from sandbox_aero.study.protocol_gates import CONFIG_ERRORS, check_gate3
from sandbox_aero.study.protocol_registry import item_values
from sandbox_aero.study.protocol_schema import U_ITEMS, Source, UItem
from sandbox_aero.study_app.formatting import number
from sandbox_aero.study_app.forms import yes_no
from sandbox_aero.study_app.i18n import schema_text, t

VALUE_WIDTH = 120  # characters of a value in the U01–U28 table
# Sources without a value in the registry: the table shows the kind of source instead.
FIXED_SOURCES = (Source.CODE_RULE, Source.FREEZE)
# The campaign count rule takes about 0.3 s; the cache keeps each rerun of the screen fast.
_derived_values = st.cache_data(show_spinner=False)(derived_values)


def show_derived_values(registry: Mapping[str, Any]) -> None:
    st.header(t("derived.header"))
    st.caption(t("derived.help"))
    try:
        values = _derived_values(registry)
    except CONFIG_ERRORS as error:
        st.error(t("derived.invalid", error=f"{type(error).__name__}: {error}"))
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
        pendings.setdefault(pending.item, []).append(pending.message)
    for message in pendings.get("A3", ()):
        st.warning(message)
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
        text = "; ".join(
            f"{where} = {json.dumps(value, ensure_ascii=False)}" for where, value in values.items()
        )
        return text if len(text) <= VALUE_WIDTH else f"{text[: VALUE_WIDTH - 1]}…"
    if all(source.kind in FIXED_SOURCES for source in item.sources):
        return " | ".join(_source(source.kind) for source in item.sources)
    return t("items.to_fill")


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
