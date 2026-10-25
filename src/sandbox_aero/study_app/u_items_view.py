"""Views of the evidence contract (A3) on T3: derived values and the items U01–U29.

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
from sandbox_aero.study_app.forms import BOOLEAN_LABELS

TO_FILL = "a preencher"
NO_PENDING = "nenhuma"
VALUE_WIDTH = 120  # characters of a value in the U01–U29 table
# Sources without a value in the registry: the table shows the kind of source instead.
FIXED_SOURCES = (Source.CODE_RULE, Source.FREEZE)
# The campaign count rule takes about 0.3 s; the cache keeps each rerun of the screen fast.
_derived_values = st.cache_data(show_spinner=False)(derived_values)


def show_derived_values(registry: Mapping[str, Any]) -> None:
    st.header("Valores derivados")
    st.caption(
        "A ferramenta calcula cada valor pela regra, a partir do registro salvo. A pessoa "
        "confere a regra e as entradas."
    )
    try:
        values = _derived_values(registry)
    except CONFIG_ERRORS as error:
        st.error(
            "Os valores derivados precisam de uma configuração de execução válida. "
            f"{type(error).__name__}: {error}"
        )
        return
    st.table(
        [
            {
                "Item": value.item,
                "Valor": _text(value.value),
                "Nome": value.name,
                "Regra": value.rule,
                "Entradas": "; ".join(f"{k} = {_text(v)}" for k, v in value.inputs.items()),
            }
            for value in values
        ]
    )


def show_u_items(registry: Mapping[str, Any]) -> None:
    st.header("Visão U01–U29")
    st.caption(
        "Para cada item do A3: a fonte, o valor atual no registro salvo e as pendências do "
        "Gate 3, inclusive as da referência r."
    )
    pendings: dict[str, list[str]] = {}
    for pending in check_gate3(registry):
        pendings.setdefault(pending.item, []).append(pending.message)
    for message in pendings.get("A3", ()):
        st.warning(message)
    st.table(
        [
            {
                "Item": item.id,
                "Nome": item.label,
                "Fonte": " | ".join(
                    f"{source.kind.value}: {', '.join(source.where)}" for source in item.sources
                ),
                "Valor atual": _current(item, item_values(registry, item)),
                "Pendências": " ".join(pendings.get(item.id, ())) or NO_PENDING,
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
        return " | ".join(source.kind.value for source in item.sources)
    return TO_FILL


def _text(value: Any) -> str:
    if isinstance(value, bool):
        return BOOLEAN_LABELS[value]
    if isinstance(value, float):
        return f"{value:.6g}"
    if isinstance(value, tuple | list):
        return ", ".join(map(_text, value)) or "nenhum"
    return str(value)
