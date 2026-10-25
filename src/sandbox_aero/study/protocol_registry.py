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
from sandbox_aero.study.config import METHOD_ROLES, ReferencePlan, ReferenceValue
from sandbox_aero.study.protocol_schema import A1_FIELDS, CARD_FIELDS, PROTOCOL_FIELDS, FieldSpec
from sandbox_aero.study.requirement_rules import RateRequirement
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


# Model keys that config._parse_condition reads for each condition kind.
CONDITION_MODEL_KEYS = {
    "nominal": (),
    "heavy_tail": ("event_probability", "event_wind_mean_kt", "event_wind_standard_deviation_kt"),
    "day_factor": ("day_factor_sigma", "block_size", "reference_block_size"),
}
_RATE = dict.fromkeys(f.name for f in fields(RateRequirement))
CONDITION_SHAPE: dict[str, Shape] = {
    "name": None,
    "index": None,
    "n_max": None,
    "model": lambda model: dict.fromkeys(
        ("kind", *CONDITION_MODEL_KEYS.get(model.get("kind"), ()))
    ),
    "reference": dict.fromkeys(f.name for f in fields(ReferenceValue)),
}
# Keys of the configuration that parse_study_config reads, plus the informative "status".
EXECUTION_SHAPE: dict[str, Shape] = {
    "protocol_version": None,
    "status": None,
    "master_seed": None,
    "scenario": dict.fromkeys(
        (
            "label",
            "route_distance_nm",
            "altitude_range_ft",
            "speed_range_kt",
            "sampling_method",
            "wind_mean_kt",
            "wind_standard_deviation_kt",
            "noise_sigma",
        )
    ),
    "reference_plan": dict.fromkeys(f.name for f in fields(ReferencePlan)),
    "campaigns": dict.fromkeys(("purpose", "count")),
    "conditions": [CONDITION_SHAPE],
    "requirements": {
        "relative_precision": None,
        "rate_confidence_level": None,
        "mean_confidence_level": None,
        "S1": _RATE,
        "S2": _RATE,
        "accuracy": _RATE,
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
