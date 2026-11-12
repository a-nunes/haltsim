"""Form fields drawn from the artifact schema (``FieldSpec``); no label is written by hand.

A field shows its name in bold, with a help tooltip (?) that holds the help text, the
item id, the type of the field, its v1.0 section and the fuel scenario example. The
control under the name has no visible label of its own. A decision field also asks for
its justification. A field that a person does not fill (automatic, or derived and not
overridable) is read-only. A coded value (a method, a role, a compatibility, a boolean)
shows by its name. The fields of one sub-step sit in one bordered card, with a thin line
between them. The functions return the values on screen; the screen saves them, and the
core validates them.

The core says which fields a Gate check requires (``protocol_gates.required_fields``).
A required name ends with "*", an optional one with "(opcional)". A required field
reports what is still missing; after a blocked "Salvar e seguir", the field shows it.
"""

from collections.abc import Mapping
from typing import Any

import streamlit as st
from streamlit.delta_generator import DeltaGenerator

from sandbox_aero.study.protocol_registry import JUSTIFICATIONS
from sandbox_aero.study.protocol_schema import (
    RANGE_LENGTH,
    FieldSpec,
    FieldType,
    ItemClass,
    MissingValue,
    Part,
    missing_values,
)
from sandbox_aero.study_app import help_links, navigation
from sandbox_aero.study_app.i18n import known, schema_text, t

BOOLEANS = (True, False)
FIELD_PREFIX = "hs-field-"  # key prefix of the block of one field; the style draws its divider
FORM_CARD = "hs-form"  # key of the bordered card that holds the fields of a sub-step
NUMBERS_PER_ROW = 3  # number parts of a mapping sit side by side, up to this many per row
NUMBER_TYPES = (FieldType.NUMBER, FieldType.INTEGER)
LIST_SEPARATOR = ";"
# Text parts that hold a short name or code, not prose: one line instead of a text area.
SINGLE_LINE_PARTS = frozenset({"label", "name", "date", "protocol_version", "cost_unit"})
REQUIRED_MARK = "*"


def marked(label: str, required: bool | None) -> str:
    """A name with its mark: "*" when required, "(opcional)" when not, none when unknown."""
    if required is None:
        return label
    return f"{label} {REQUIRED_MARK}" if required else f"{label} {t('form.optional')}"


def required_note() -> None:
    """One line at the top of a form card: what the marks mean."""
    st.caption(t("form.required_note"))


def section_input(
    specs: tuple[FieldSpec, ...],
    values: Mapping[str, Any],
    *,
    key: str,
    required: frozenset[str] = frozenset(),
) -> dict[str, Any]:
    """Draw the fields of one section or card; return its values as shown on screen.

    ``required`` holds the ids of the required fields, from the core. A key absent from
    ``values`` stays absent while its field is empty, so drawing and saving an unchanged
    section keeps its content (and its Gate approval).
    """
    result = dict(values)
    justifications = dict(values.get(JUSTIFICATIONS) or {})
    for spec in specs:
        value, justification = field_input(
            spec,
            values.get(spec.key),
            justifications.get(spec.key),
            key=f"{key}.{spec.key}",
            required=spec.id in required,
        )
        put(result, spec.key, value)
        if spec.requires_justification:
            put(justifications, spec.key, justification)
    if justifications or JUSTIFICATIONS in values:
        result[JUSTIFICATIONS] = justifications
    return result


def specs_of(specs: tuple[FieldSpec, ...], parts: tuple[str, ...]) -> tuple[FieldSpec, ...]:
    """The fields whose ids are in ``parts``, in the order of ``parts``."""
    by_id = {spec.id: spec for spec in specs}
    return tuple(by_id[part] for part in parts if part in by_id)


def form_card() -> DeltaGenerator:
    """The bordered card that holds the fields of one sub-step."""
    return st.container(border=True, key=FORM_CARD)


def field_input(
    spec: FieldSpec, value: Any, justification: Any, *, key: str, required: bool = False
) -> tuple[Any, Any]:
    """Draw one field; return its value and its justification (None without one).

    A required field reports what is missing in it to the sub-step (``report_missing``).
    """
    disabled = not spec.editable
    label = field_label(spec)
    with st.container(key=FIELD_PREFIX + key):
        mark = _mark(required) if spec.editable else ""
        st.markdown(f"**{label}** {mark}".rstrip(), help=field_help(spec))
        if spec.parts and spec.field_type is FieldType.MAPPING:
            value = parts_input(
                spec.parts,
                value,
                disabled=disabled,
                key=key,
                owner=spec.id,
                required=required or None,
            )
        else:
            value = _control(
                label,
                spec.field_type,
                value,
                choices=spec.choices,
                item_type=spec.item_type,
                parts=spec.parts,
                owner=spec.id,
                help=None,
                disabled=disabled,
                key=key,
                label_visibility="collapsed",
            )
        text = None
        if spec.requires_justification:
            reason = marked(t("form.justification"), required)
            text = st.text_area(reason, justification or "", key=f"{key}.why") or None
        if required:
            show_missing([missing_text(spec, item) for item in missing_values(spec, value, text)])
        return value, text


def _mark(required: bool) -> str:
    return REQUIRED_MARK if required else t("form.optional")


def missing_text(spec: FieldSpec, missing: MissingValue) -> str:
    """What is missing, in plain words: the field, one of its parts or its justification."""
    name = field_label(spec)
    if missing.justification:
        return t("form.missing_reason", field=name)
    if missing.part is not None:
        parts = {part.key: part for part in spec.parts}
        part = parts.get(missing.part)
        shown = part_label(part, owner=spec.id) if part else missing.part
        return t("form.missing_part", part=shown, field=name)
    return t("form.missing_field", field=name)


def show_missing(texts: list[str]) -> None:
    """Report ``texts`` to the sub-step; after a blocked save, show them here too."""
    if not texts:
        return
    navigation.report_missing(texts)
    if navigation.missing_shown():
        st.error("\n".join(f"- {text}" for text in texts), icon=":material/error:")


def field_label(spec: FieldSpec) -> str:
    return schema_text(f"field.{spec.id}.label", spec.label)


def field_help(spec: FieldSpec) -> str:
    """Tooltip text: the help, the item id, type and section, and the fuel example.

    The section is a link that opens the methodology at that section, in Help.
    """
    help = schema_text(f"field.{spec.id}.help", spec.help)
    kind = t(f"type.{ItemClass(spec.item_class).name}")
    section = help_links.linked_sections(spec.section)
    return "\n\n".join(
        (
            help,
            t("form.type", id=spec.id, kind=kind, section=section),
            t("form.example", example=_example_text(spec)),
        )
    )


def part_label(part: Part, *, owner: str | None = None) -> str:
    """Name of a part: the schema label of field ``owner``, or the name of its key.

    A configuration key has its name in the catalog under ``config.<label>``.
    """
    if owner is not None and part.label != part.key:
        return schema_text(f"field.{owner}.part.{part.key}", part.label)
    if known(f"config.{part.label}"):
        return t(f"config.{part.label}")
    return part.label


def part_help(part: Part, *, owner: str | None = None) -> str | None:
    """Tooltip of a part: what it means, how to choose it and an example, with its code.

    A part of a schema field has its help in the schema; a configuration key has it in
    the catalog. A key with no help of its own says only its code.
    """
    if owner is not None and part.help:
        return schema_text(f"field.{owner}.part.{part.key}.help", part.help)
    if known(f"config.{part.label}.help"):
        return help_links.linked_sections(t(f"config.{part.label}.help", code=part.key))
    if known(f"config.{part.label}"):
        return t("form.code_only", code=part.key)
    return None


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
    with st.container(key=FIELD_PREFIX + key):
        st.markdown(f"**{field_label(spec)}**", help=field_help(spec))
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
    required: bool | None = None,
) -> dict[str, Any] | None:
    """Draw the fixed keys of a mapping; keys outside the parts stay as they are.

    ``owner`` is the id of the field that holds the parts; it names them in English.
    ``required`` marks the parts: with True, a part is required unless the core gives
    it a default; with None, the parts carry no mark.
    """
    original = value if isinstance(value, dict) else {}
    shown: dict[str, Any] = {}
    for row in _rows(parts):
        places = st.columns(NUMBERS_PER_ROW) if len(row) > 1 else (st.container(),)
        for place, part in zip(places, row):
            with place:
                mark = None if required is None else required and part.required
                shown[part.key] = _part_control(
                    part, original, key=key, disabled=disabled, owner=owner, required=mark
                )
    if not isinstance(value, dict) and all(item is None for item in shown.values()):
        return value  # an absent or malformed value stays as it is until a part is filled
    result = dict(original)  # keeps keys outside the parts; Gate checks report them
    for name, item in shown.items():
        put(result, name, item)  # an absent part stays absent while it is empty
    return result


def _rows(parts: tuple[Part, ...]) -> list[tuple[Part, ...]]:
    """Parts in rows: consecutive number parts share a row; any other part has its own."""
    rows: list[tuple[Part, ...]] = []
    for part in parts:
        numeric = part.field_type in NUMBER_TYPES
        if numeric and rows and rows[-1][-1].field_type in NUMBER_TYPES:
            if len(rows[-1]) < NUMBERS_PER_ROW:
                rows[-1] = (*rows[-1], part)
                continue
        rows.append((part,))
    return rows


def _part_control(
    part: Part,
    values: Mapping[str, Any],
    *,
    key: str,
    disabled: bool,
    owner: str | None,
    required: bool | None,
) -> Any:
    label = marked(part_label(part, owner=owner), required)
    value, help = values.get(part.key), part_help(part, owner=owner)
    if part.length == RANGE_LENGTH:
        return _range_input(label, value, help=help, disabled=disabled, key=f"{key}.{part.key}")
    if part.field_type is FieldType.TEXT and part.key in SINGLE_LINE_PARTS:
        text = st.text_input(
            label, value or "", help=help, disabled=disabled, key=f"{key}.{part.key}"
        )
        return text or None
    return _control(
        label,
        part.field_type,
        value,
        choices=part.choices,
        item_type=part.item_type,
        help=help,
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
    label_visibility: str = "visible",
) -> Any:
    common = {"help": help, "disabled": disabled, "key": key, "label_visibility": label_visibility}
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
            if label_visibility == "visible":
                st.markdown(f"**{label}**", help=help)
            st.json(value or {})
            return value
    raise NotImplementedError(f"No form control for {field_type.value} without parts: {label}")


def _range_input(
    label: str, value: Any, *, help: str | None, disabled: bool, key: str
) -> list[Any] | None:
    """A range as two numbers side by side, lower and upper; empty while both are empty."""
    bounds = value if isinstance(value, list) and len(value) == RANGE_LENGTH else [None, None]
    st.markdown(label, help=help)
    lower, upper = st.columns(2)
    shown = [
        place.number_input(
            t(f"form.range_{side}"),
            value=bound if isinstance(bound, int | float) and not isinstance(bound, bool) else None,
            format="%g",
            disabled=disabled,
            key=f"{key}.{side}",
        )
        for place, side, bound in zip((lower, upper), ("lower", "upper"), bounds)
    ]
    return None if all(bound is None for bound in shown) else shown


def _numbers_input(
    label: str,
    value: Any,
    item_type: FieldType,
    *,
    help: str | None,
    disabled: bool,
    key: str,
    label_visibility: str,
) -> list[Any] | None:
    """A list of numbers as one text. An item that is not a number stays as text, so the
    check reports it; a blank text is an empty list (or stays absent)."""
    text = f"{LIST_SEPARATOR} ".join(map(str, value)) if isinstance(value, list) else ""
    note = t("form.list_note", separator=LIST_SEPARATOR)
    help = f"{help} {note}" if help else note
    shown = st.text_input(
        label, text, help=help, disabled=disabled, key=key, label_visibility=label_visibility
    )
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
    label_visibility: str,
) -> list[Any] | None:
    """A list of mappings: the parts of each item, plus an empty item to add one.

    The list only grows: an item, once saved, stays (for example, the U27 amendments).
    With no item yet, a checkbox records the answer "none" as the empty list.
    """
    if label_visibility == "visible":
        st.markdown(f"**{label}**", help=help)
    items = value if isinstance(value, list) else []
    shown = []
    for number, item in enumerate([*items, {}], start=1):
        st.caption(t("form.item", number=number) if number <= len(items) else t("form.new_item"))
        result = parts_input(parts, item, disabled=disabled, key=f"{key}.{number}", owner=owner)
        if result or number <= len(items):
            shown.append(result)
    if not items and not shown:
        none = st.checkbox(
            t("form.no_items"), value=value == [], disabled=disabled, key=f"{key}.none"
        )
        return [] if none else None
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
