"""Form fields drawn from the artifact schema (``FieldSpec``); no label is written by hand.

A field shows its name first, then its id. The help tooltip holds the help text, the type
of the field, its v1.0 section and the fuel scenario example. A decision field also asks
for its justification. A field that a person does not fill (automatic, or derived and not
overridable) is read-only. A coded value (a method, a role, a compatibility, a boolean)
shows by its name. The functions return the values on screen; the screen saves them, and
the core validates them.
"""

from collections.abc import Mapping
from typing import Any

import streamlit as st

from sandbox_aero.study.protocol_registry import JUSTIFICATIONS
from sandbox_aero.study.protocol_schema import FieldSpec, FieldType, ItemClass, Part
from sandbox_aero.study_app.i18n import known, schema_text, t

BOOLEANS = (True, False)
LIST_SEPARATOR = ";"
# Text parts that hold a short name or code, not prose: one line instead of a text area.
SINGLE_LINE_PARTS = frozenset({"label", "name", "date", "protocol_version", "cost_unit"})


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
        put(result, spec.key, value)
        if spec.requires_justification:
            put(justifications, spec.key, justification)
    if justifications or JUSTIFICATIONS in values:
        result[JUSTIFICATIONS] = justifications
    return result


def field_input(spec: FieldSpec, value: Any, justification: Any, *, key: str) -> tuple[Any, Any]:
    """Draw one field; return its value and its justification (None without one)."""
    disabled = not spec.editable
    with st.container(border=True):
        label, help = field_title(spec), field_help(spec)
        if spec.parts and spec.field_type is FieldType.MAPPING:
            st.markdown(f"**{label}**", help=help)
            value = parts_input(spec.parts, value, disabled=disabled, key=key, owner=spec.id)
        else:
            value = _control(
                label,
                spec.field_type,
                value,
                choices=spec.choices,
                item_type=spec.item_type,
                parts=spec.parts,
                owner=spec.id,
                help=help,
                disabled=disabled,
                key=key,
            )
        if not spec.requires_justification:
            return value, None
        text = st.text_area(
            t("form.justification", label=label), justification or "", key=f"{key}.why"
        )
        return value, text or None


def field_title(spec: FieldSpec) -> str:
    """The name of the field in the session language, then its id."""
    return f"{field_label(spec)} ({spec.id})"


def field_label(spec: FieldSpec) -> str:
    return schema_text(f"field.{spec.id}.label", spec.label)


def field_help(spec: FieldSpec) -> str:
    """Tooltip text: the help, the type and section of the field, and the fuel example."""
    help = schema_text(f"field.{spec.id}.help", spec.help)
    kind = t(f"type.{ItemClass(spec.item_class).name}")
    return "\n\n".join(
        (
            help,
            t("form.type", kind=kind, section=spec.section),
            t("form.example", example=_example_text(spec)),
        )
    )


def part_label(part: Part, *, owner: str | None = None) -> str:
    """Name of a part: the schema label of field ``owner``, or the configuration key.

    A configuration key with a name in the catalogs shows as "name (key)", because the
    exported a3-config.json uses the key.
    """
    if part.label != part.key:
        return schema_text(f"field.{owner}.part.{part.key}", part.label)
    if known(f"config.{part.key}"):
        return f"{t(f'config.{part.key}')} ({part.key})"
    return part.label


def option_label(value: Any) -> str:
    """Name of a coded value: a method with its description, a role, a kind, Sim or Não."""
    if isinstance(value, bool):
        return yes_no(value)
    if known(f"method.{value}.name"):
        return f"{method_name(value)} — {t(f'method.{value}.description')}"
    if known(f"choice.{value}"):
        return t(f"choice.{value}")
    return str(value)


def method_name(value: Any) -> str:
    """Name of a stopping method; an unknown method shows its code."""
    return t(f"method.{value}.name") if known(f"method.{value}.name") else str(value)


def grid_input(
    spec: FieldSpec, value: Any, *, rows: tuple[str, ...], columns: tuple[str, ...], key: str
) -> dict[str, Any] | None:
    """Draw a mapping of mappings as a grid of texts, one per row and column (U26).

    Rows and columns come from the core. Keys outside them stay as they are.
    """
    original = value if isinstance(value, dict) else {}
    result = dict(original)
    with st.container(border=True):
        st.markdown(f"**{field_title(spec)}**", help=field_help(spec))
        for column, name in zip(st.columns(len(columns) + 1), ("", *columns)):
            column.markdown(f"**{name}**")
        for row in rows:
            cells = st.columns(len(columns) + 1)
            cells[0].markdown(f"**{row}**")
            current = original.get(row) if isinstance(original.get(row), dict) else {}
            entry = dict(current)
            for cell, column in zip(cells[1:], columns):
                text = cell.text_area(
                    f"{row} · {column}",
                    current.get(column) or "",
                    key=f"{key}.{row}.{column}",
                    label_visibility="collapsed",
                )
                put(entry, column, text or None)
            if entry or row in original:
                result[row] = entry
    return result if result or value is not None else None


def parts_input(
    parts: tuple[Part, ...],
    value: Any,
    *,
    key: str,
    disabled: bool = False,
    owner: str | None = None,
) -> dict[str, Any] | None:
    """Draw the fixed keys of a mapping; keys outside the parts stay as they are.

    ``owner`` is the id of the field that holds the parts; it names them in English.
    """
    original = value if isinstance(value, dict) else {}
    shown = {
        part.key: _part_control(part, original, key=key, disabled=disabled, owner=owner)
        for part in parts
    }
    if not isinstance(value, dict) and all(item is None for item in shown.values()):
        return value  # an absent or malformed value stays as it is until a part is filled
    result = dict(original)  # keeps keys outside the parts; Gate checks report them
    for name, item in shown.items():
        put(result, name, item)  # an absent part stays absent while it is empty
    return result


def _part_control(
    part: Part, values: Mapping[str, Any], *, key: str, disabled: bool, owner: str | None
) -> Any:
    label, value = part_label(part, owner=owner), values.get(part.key)
    if part.field_type is FieldType.TEXT and part.key in SINGLE_LINE_PARTS:
        text = st.text_input(label, value or "", disabled=disabled, key=f"{key}.{part.key}")
        return text or None
    return _control(
        label,
        part.field_type,
        value,
        choices=part.choices,
        item_type=part.item_type,
        help=None,
        disabled=disabled,
        key=f"{key}.{part.key}",
    )


def _control(
    label: str,
    field_type: FieldType,
    value: Any,
    *,
    choices: tuple[str, ...],
    item_type: FieldType | None = None,
    parts: tuple[Part, ...] = (),
    owner: str | None = None,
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
            return _select(label, BOOLEANS, value, format_func=yes_no, **common)
        case FieldType.ENUM:
            return _select(label, choices, value, format_func=option_label, **common)
        case FieldType.LIST if item_type is FieldType.ENUM:
            chosen = value if isinstance(value, list) else []
            options = (*choices, *(item for item in chosen if item not in choices))
            selected = st.multiselect(
                label,
                options,
                default=chosen,
                format_func=option_label,
                placeholder=t("form.choose"),
                **common,
            )
            return selected if selected or value is not None else None
        case FieldType.LIST if item_type in (FieldType.NUMBER, FieldType.INTEGER):
            return _numbers_input(label, value, item_type, **common)
        case FieldType.LIST if parts:
            return _mappings_input(label, parts, value, owner=owner, **common)
        case FieldType.MAPPING:
            # A free mapping is edited through parts that the screen gets from the core
            # (for example, the parameters of the method); without parts it is read-only.
            st.markdown(f"**{label}**", help=help)
            st.json(value or {})
            return value
    raise NotImplementedError(f"No form control for {field_type.value} without parts: {label}")


def _numbers_input(
    label: str, value: Any, item_type: FieldType, *, help: str | None, disabled: bool, key: str
) -> list[Any] | None:
    """A list of numbers as one text. An item that is not a number stays as text, so the
    check reports it; a blank text is an empty list (or stays absent)."""
    text = f"{LIST_SEPARATOR} ".join(map(str, value)) if isinstance(value, list) else ""
    note = t("form.list_note", separator=LIST_SEPARATOR)
    help = f"{help} {note}" if help else note
    shown = st.text_input(label, text, help=help, disabled=disabled, key=key)
    if not shown.strip():
        return None if value is None else []
    return [_number(item.strip(), item_type) for item in shown.split(LIST_SEPARATOR)]


def _number(text: str, item_type: FieldType) -> Any:
    try:
        return int(text) if item_type is FieldType.INTEGER else float(text)
    except ValueError:
        return text


def _mappings_input(
    label: str,
    parts: tuple[Part, ...],
    value: Any,
    *,
    owner: str | None,
    help: str | None,
    disabled: bool,
    key: str,
) -> list[Any] | None:
    """A list of mappings: the parts of each item, plus an empty item to add one.

    The list only grows: an item, once saved, stays (for example, the U27 amendments).
    """
    st.markdown(f"**{label}**", help=help)
    items = value if isinstance(value, list) else []
    shown = []
    for number, item in enumerate([*items, {}], start=1):
        st.caption(t("form.item", number=number) if number <= len(items) else t("form.new_item"))
        result = parts_input(parts, item, disabled=disabled, key=f"{key}.{number}", owner=owner)
        if result or number <= len(items):
            shown.append(result)
    return shown if shown or value is not None else None


def _select(label: str, options: tuple[Any, ...], value: Any, **kwargs: Any) -> Any:
    # A value outside the domain stays visible; the Gate check reports it.
    options = options if value is None or value in options else (*options, value)
    index = None if value is None else options.index(value)
    return st.selectbox(label, options, index=index, placeholder=t("form.choose"), **kwargs)


def yes_no(option: Any) -> str:
    """Sim or Não (Yes or No); a value that is not a boolean shows as it is."""
    if isinstance(option, bool):
        return t("common.yes") if option else t("common.no")
    return str(option)


def _example_text(spec: FieldSpec) -> str:
    example = spec.example
    if isinstance(example, dict):
        labels = {part.key: part_label(part, owner=spec.id) for part in spec.parts}
        return "; ".join(
            f"{labels.get(name, name)}: {_example_text_of(item)}" for name, item in example.items()
        )
    return _example_text_of(example)


def _example_text_of(value: Any) -> str:
    if isinstance(value, list):
        return "; ".join(map(_example_text_of, value))
    if isinstance(value, dict):
        return ", ".join(f"{name}: {item}" for name, item in value.items())
    return method_name(value) if known(f"method.{value}.name") else option_label(value)


def put(target: dict[str, Any], key: str, value: Any) -> None:
    """Set ``key``; an absent key stays absent while its value is empty."""
    if value is not None or key in target:
        target[key] = value
