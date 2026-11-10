"""Study registry: the JSON file with A1, A2 and A3 (prototype context, §5.2 and §5.3).

The registry is the single source of truth of a study. It is a plain JSON mapping:
``a1`` (the A1 fields), ``a2.metodos`` (the ordered method cards), ``a3.execucao`` (the
``study-*`` configuration without ``methods`` and ``excluded_methods``) and
``a3.protocolo`` (the A3 items that the configuration does not keep). A decision field
keeps its justification under the same key in the ``justificativas`` mapping of its
section or card. ``None`` is an absent value. Field values are leaves of the structure:
``protocol_schema.validate_value`` checks their content and reports pendings.
"""

import hashlib
import json
from collections.abc import Callable, Mapping
from copy import deepcopy
from dataclasses import fields
from pathlib import Path
from typing import Any

from sandbox_aero.study.adequacy import INCOMPATIBLE
from sandbox_aero.study.config import METHOD_ROLES, ReferenceValue
from sandbox_aero.study.protocol_schema import (
    A1_FIELDS,
    CAMPAIGN_PARTS,
    CARD_FIELDS,
    CONDITION_KIND,
    CONDITION_MODEL_PARTS,
    CONDITION_PARTS,
    PROTOCOL_FIELDS,
    RATE_PARTS,
    RATE_REQUIREMENTS,
    REFERENCE_PLAN_PARTS,
    REQUIREMENT_PARTS,
    SCENARIO_PARTS,
    FieldSpec,
    Part,
    Source,
    UItem,
)
from sandbox_aero.study.run_outputs import replace_json

JUSTIFICATIONS = "justificativas"
SECTIONS = ("a1", "a2", "a3")
REGISTRY_FILE = "estudo.json"  # registry file inside a study folder (context §5.2)

# A shape is None (leaf), a mapping of allowed keys, a one-item list (shape of every item)
# or a function of the mapping value that returns its allowed keys.
type Shape = None | dict[str, Shape] | list[Shape] | Callable[[Mapping[str, Any]], Shape]


def _fields_shape(specs: tuple[FieldSpec, ...]) -> dict[str, Shape]:
    shape: dict[str, Shape] = dict.fromkeys(spec.key for spec in specs)
    shape[JUSTIFICATIONS] = dict.fromkeys(spec.key for spec in specs if spec.requires_justification)
    return shape


def _keys(parts: tuple[Part, ...]) -> dict[str, Shape]:
    return dict.fromkeys(part.key for part in parts)


CONDITION_SHAPE: dict[str, Shape] = {
    **_keys(CONDITION_PARTS),
    "model": lambda model: _keys(
        (CONDITION_KIND, *CONDITION_MODEL_PARTS.get(model.get("kind"), ()))
    ),
    "reference": dict.fromkeys(f.name for f in fields(ReferenceValue)),
}
# Keys of the configuration that parse_study_config reads, plus the informative "status".
EXECUTION_SHAPE: dict[str, Shape] = {
    "protocol_version": None,
    "status": None,
    "master_seed": None,
    "scenario": _keys(SCENARIO_PARTS),
    "reference_plan": _keys(REFERENCE_PLAN_PARTS),
    "campaigns": _keys(CAMPAIGN_PARTS),
    "conditions": [CONDITION_SHAPE],
    "requirements": {
        **_keys(REQUIREMENT_PARTS),
        **dict.fromkeys(RATE_REQUIREMENTS, _keys(RATE_PARTS)),
    },
}
CARD_SHAPE = _fields_shape(CARD_FIELDS)
REGISTRY_SHAPE: dict[str, Shape] = {
    "a1": _fields_shape(A1_FIELDS),
    "a2": {"metodos": [CARD_SHAPE]},
    "a3": {"execucao": EXECUTION_SHAPE, "protocolo": _fields_shape(PROTOCOL_FIELDS)},
}


def new_registry() -> dict[str, Any]:
    """Empty registry from the schema: every field absent, no cards and no conditions."""
    return _empty(REGISTRY_SHAPE)


def new_card() -> dict[str, Any]:
    """Empty A2 card from the schema: every field absent."""
    return _empty(CARD_SHAPE)


def new_condition() -> dict[str, Any]:
    """Empty condition of the execution configuration: every key absent, no ``r`` yet."""
    return {**_empty(CONDITION_SHAPE), "reference": None}  # an empty r would not parse


def load_registry(path: Path) -> dict[str, Any]:
    """Read a registry; an unknown key at any level is a ``ValueError`` with its path."""
    registry = json.loads(path.read_text(encoding="utf-8"))
    _check(registry, REGISTRY_SHAPE, "")
    return registry


def save_registry(registry: Mapping[str, Any], path: Path) -> Path:
    """Atomic write; refuses a registry that ``load_registry`` would refuse."""
    _check(registry, REGISTRY_SHAPE, "")
    return replace_json(path, registry)


def create_study(registry: Mapping[str, Any], folder: Path) -> Path:
    """Write ``registry`` as the registry of a new study folder; an existing folder is refused."""
    _check(registry, REGISTRY_SHAPE, "")
    if folder.exists():
        raise ValueError(f"A pasta {folder} já existe. Escolha uma pasta nova.")
    folder.mkdir(parents=True)
    return save_registry(registry, folder / REGISTRY_FILE)


def study_folders_in(work_folder: Path) -> tuple[Path, ...]:
    """Subfolders of ``work_folder`` that hold a registry, by name; none if it is missing."""
    if not work_folder.is_dir():
        return ()
    return tuple(sorted(p.parent for p in work_folder.glob(f"*/{REGISTRY_FILE}")))


def free_study_folder(work_folder: Path, name: str) -> Path:
    """First unused folder ``name``, ``name-2``, ``name-3``... in ``work_folder``.

    A study never takes an existing folder, so a new copy never overwrites an earlier one.
    """
    folder = work_folder / name
    number = 2
    while folder.exists():
        folder = work_folder / f"{name}-{number}"
        number += 1
    return folder


def export_a3_config(registry: Mapping[str, Any]) -> dict[str, Any]:
    """Execution configuration of the ``study-*`` commands (context §5.3).

    Cards marked ``incompativel_com_perfil`` become ``excluded_methods``, with the
    compatibility justification as the reason. The other cards with a valid role become
    ``methods``, in card order. A card without a valid role is a draft that Gate 2 reports.
    """
    cards = registry["a2"]["metodos"]
    return deepcopy(
        {
            **registry["a3"]["execucao"],
            "methods": [
                _method(card)
                for card in cards
                if not _is_excluded(card) and card.get("role") in METHOD_ROLES
            ],
            "excluded_methods": [_excluded_method(card) for card in cards if _is_excluded(card)],
        }
    )


def comparison_set(registry: Mapping[str, Any]) -> tuple[str, ...]:
    """Labels of the exported methods eligible to A5, in card order (U04; rows of U26)."""
    methods = export_a3_config(registry)["methods"]
    return tuple(method["label"] for method in methods if method["eligible_for_a5"] is True)


def item_values(registry: Mapping[str, Any], item: UItem) -> dict[str, Any]:
    """Filled values of one A3 item by source location (U01–U28 view).

    A card source gives the value of each card by card label. A code rule or a freeze
    output has no value in the registry. A blank value is left out.
    """
    a3 = registry.get("a3") or {}
    cards = (registry.get("a2") or {}).get("metodos") or []
    values = {}
    for source in item.sources:
        for where in source.where:
            match source.kind:
                case Source.EXECUTION:
                    value = _resolve(a3.get("execucao"), where.split("."))
                case Source.PROTOCOL:
                    value = (a3.get("protocolo") or {}).get(where)
                case Source.CARD:
                    labels = (card_label(card, n) for n, card in enumerate(cards, start=1))
                    value = {label: card.get(where) for label, card in zip(labels, cards)} or None
                case _:
                    continue
            if _filled(value):
                values[where] = value
    return values


def _resolve(value: Any, path: list[str]) -> Any:
    """Value at a dotted path; ``name[]`` maps the rest of the path over a list."""
    for position, segment in enumerate(path):
        if segment.endswith("[]"):
            items = value.get(segment[:-2]) if isinstance(value, dict) else None
            return [_resolve(item, path[position + 1 :]) for item in items or []] or None
        value = value.get(segment) if isinstance(value, dict) else None
    return value


def _filled(value: Any) -> bool:
    """A stored empty list or mapping is an answer ("none"); None and blank text are not."""
    if isinstance(value, dict | list):
        items = list(value.values() if isinstance(value, dict) else value)
        return not items or any(map(_filled, items))
    return value is not None and not (isinstance(value, str) and not value.strip())


def a3_hash(registry: Mapping[str, Any]) -> str:
    """SHA-256 of A1, A2 and A3 in canonical JSON; the approvals live in another file."""
    return _sha256({section: registry.get(section) for section in SECTIONS})


def section_hash(registry: Mapping[str, Any], section: str) -> str:
    """SHA-256 of one section in canonical JSON; a Gate approval records it."""
    if section not in SECTIONS:
        raise ValueError(f"unknown registry section: {section}; use one of {SECTIONS}")
    return _sha256(registry.get(section))


def _sha256(value: Any) -> str:
    canonical = json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def card_label(card: Mapping[str, Any], number: int) -> str:
    """Name of a card on screen and in pendings: its label, its method or its position."""
    identifier = card.get("identifier")
    if isinstance(identifier, dict) and (identifier.get("label") or identifier.get("name")):
        return identifier.get("label") or identifier["name"]
    return f"Cartão {number}"


def _is_excluded(card: Mapping[str, Any]) -> bool:
    return card.get("compatibility") == INCOMPATIBLE


def _identity(card: Mapping[str, Any]) -> dict[str, Any]:
    identifier = card.get("identifier") or {}  # A2.01 keeps the pair {name, label}
    return {
        "name": identifier.get("name"),
        "label": identifier.get("label"),
        "role": card.get("role"),
        "family": card.get("family"),
    }


def _method(card: Mapping[str, Any]) -> dict[str, Any]:
    return {
        **_identity(card),
        "eligible_for_a5": card.get("eligible_for_a5"),
        "parameters": card.get("parameters"),
    }


def _excluded_method(card: Mapping[str, Any]) -> dict[str, Any]:
    justifications = card.get(JUSTIFICATIONS) or {}
    return {
        **_identity(card),
        "a5_state": INCOMPATIBLE,
        "reason": justifications.get("compatibility"),
    }


def _empty(shape: Shape) -> Any:
    if isinstance(shape, dict):
        return {key: _empty(item) for key, item in shape.items()}
    return [] if isinstance(shape, list) else None


def _check(value: Any, shape: Shape, path: str) -> None:
    if value is None or shape is None:
        return
    if isinstance(shape, list):
        if not isinstance(value, list):
            raise ValueError(f"{path}: expected a list, got {type(value).__name__}")
        for index, item in enumerate(value):
            _check(item, shape[0], f"{path}[{index}]")
        return
    if not isinstance(value, dict):
        raise ValueError(f"{path or 'registry'}: expected an object, got {type(value).__name__}")
    allowed = shape(value) if callable(shape) else shape
    for key, item in value.items():
        child = f"{path}.{key}" if path else key
        if key not in allowed:
            raise ValueError(f"unknown key {child}")
        _check(item, allowed[key], child)
