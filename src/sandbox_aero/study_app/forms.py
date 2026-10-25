"""Form fields drawn from the artifact schema (``FieldSpec``); no label is written by hand.

A field shows its label, help, class, v0.3 section and the scenario 01 example. A decision
field also asks for its justification. A field that a person does not fill (automatic, or
derived and not overridable) is read-only. The functions return the values on screen;
the screen saves them, and the core validates them.
"""

from collections.abc import Mapping
from typing import Any

import streamlit as st

from sandbox_aero.study.protocol_registry import JUSTIFICATIONS
from sandbox_aero.study.protocol_schema import FieldSpec, FieldType, Part

BOOLEAN_LABELS = {True: "Sim", False: "Não"}


def section_input(
    specs: tuple[FieldSpec, ...], values: Mapping[str, Any], *, key: str
) -> dict[str, Any]:
    """Draw the fields of one section or card; return its values as shown on screen.

    A key absent from ``values`` stays absent while its field is empty, so drawing and
    saving an unchanged section keeps its content (and its Gate approval).
    """
    result = dict(values)
    justifications = dict(values.get(JUSTIFICATIONS) or {})
    for spec in specs:
        value, justification = field_input(
            spec,
            values.get(spec.key),
            justifications.get(spec.key),
            key=f"{key}.{spec.key}",
        )
        _put(result, spec.key, value)
        if spec.requires_justification:
            _put(justifications, spec.key, justification)
    if justifications or JUSTIFICATIONS in values:
        result[JUSTIFICATIONS] = justifications
    return result


def field_input(spec: FieldSpec, value: Any, justification: Any, *, key: str) -> tuple[Any, Any]:
    """Draw one field; return its value and its justification (None without one)."""
    disabled = not spec.editable
    with st.container(border=True):
        label = f"{spec.id} {spec.label}"
        extension = "" if spec.core else " · extensão"
        st.caption(f"Classe: {spec.item_class.value} · v0.3 {spec.section}{extension}")
        if spec.parts:
            st.markdown(f"**{label}**", help=spec.help)
            value = _parts_input(spec.parts, value, disabled=disabled, key=key)
        else:
            value = _control(
                label,
                spec.field_type,
                value,
                choices=spec.choices,
                item_type=spec.item_type,
                help=spec.help,
                disabled=disabled,
                key=key,
            )
        st.caption(f"Exemplo do cenário 01: {_example_text(spec)}")
        if not spec.requires_justification:
            return value, None
        text = st.text_area(f"Justificativa: {label}", justification or "", key=f"{key}.why")
        return value, text or None


def _parts_input(
    parts: tuple[Part, ...], value: Any, *, disabled: bool, key: str
) -> dict[str, Any] | None:
    original = value if isinstance(value, dict) else {}
    shown = {
        part.key: _control(
            part.label,
            part.field_type,
            original.get(part.key),
            choices=part.choices,
            help=None,
            disabled=disabled,
            key=f"{key}.{part.key}",
        )
        for part in parts
    }
    if not isinstance(value, dict) and all(item is None for item in shown.values()):
        return value  # an absent or malformed value stays as it is until a part is filled
    result = dict(original)  # keeps keys outside the parts; Gate checks report them
    for name, item in shown.items():
        _put(result, name, item)  # an absent part stays absent while it is empty
    return result


def _control(
    label: str,
    field_type: FieldType,
    value: Any,
    *,
    choices: tuple[str, ...],
    item_type: FieldType | None = None,
    help: str | None,
    disabled: bool,
    key: str,
) -> Any:
    common = {"help": help, "disabled": disabled, "key": key}
    match field_type:
        case FieldType.TEXT:
            return st.text_area(label, value or "", **common) or None
        case FieldType.NUMBER:
            return st.number_input(label, value=value, format="%g", **common)
        case FieldType.INTEGER:
            return st.number_input(label, value=value, step=1, **common)
        case FieldType.BOOLEAN:
            # Three states: an absent answer stays None, so the Gate check reports it.
            return _select(label, tuple(BOOLEAN_LABELS), value, format_func=_yes_no, **common)
        case FieldType.ENUM:
            return _select(label, choices, value, **common)
        case FieldType.LIST if item_type is FieldType.ENUM:
            chosen = value if isinstance(value, list) else []
            options = (*choices, *(item for item in chosen if item not in choices))
            selected = st.multiselect(
                label, options, default=chosen, placeholder="Escolha", **common
            )
            return selected if selected or value is not None else None
        case FieldType.MAPPING:
            # A free mapping is edited through parts that the screen gets from the core
            # (for example, the parameters of the method); without parts it is read-only.
            st.markdown(f"**{label}**", help=help)
            st.json(value or {})
            return value
    # shortcut: lists of numbers or of mappings (A3 U08, U27) have no control yet; add one
    # with the screen that needs it.
    raise NotImplementedError(f"No form control for {field_type.value} without parts: {label}")


def _select(label: str, options: tuple[Any, ...], value: Any, **kwargs: Any) -> Any:
    # A value outside the domain stays visible; the Gate check reports it.
    options = options if value is None or value in options else (*options, value)
    index = None if value is None else options.index(value)
    return st.selectbox(label, options, index=index, placeholder="Escolha", **kwargs)


def _yes_no(option: Any) -> str:
    return BOOLEAN_LABELS.get(option, str(option))


def _example_text(spec: FieldSpec) -> str:
    example = spec.example
    if isinstance(example, dict):
        labels = {part.key: part.label for part in spec.parts}
        return "; ".join(f"{labels.get(name, name)}: {item}" for name, item in example.items())
    if isinstance(example, list):
        return "; ".join(map(str, example))
    return str(example)


def _put(target: dict[str, Any], key: str, value: Any) -> None:
    if value is not None or key in target:
        target[key] = value
