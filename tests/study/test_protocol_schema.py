import importlib.util
import json
import re
from dataclasses import fields, replace
from pathlib import Path

import pytest

from sandbox_aero.study.config import METHOD_ROLES, PROCEDURES, MethodSpec
from sandbox_aero.study.protocol_schema import (
    A1_FIELDS,
    CARD_FIELDS,
    PROTOCOL_FIELDS,
    U_ITEMS,
    Artifact,
    FieldType,
    ItemClass,
    MissingValue,
    Source,
    missing_values,
    parameter_parts,
    validate_value,
)

ALL_FIELDS = (*A1_FIELDS, *CARD_FIELDS, *PROTOCOL_FIELDS)
REDUCED_CONFIG = Path(__file__).parents[1] / "fixtures" / "study-config-reduced.json"
# Terms the glossary removes (methodology/glossario.md, "Sai" of §1 and §4 "Preferir").
REMOVED_TERMS = (
    "chamada",
    "online",
    "replicaç",
    "precisão fixa",
    "regra fixa",
    "critério fixo",
    "adequado com tolerância",
    "meia-largura",
    "seed",
    "linha de base",
    "ponto de decisão",
    "cartão",
    "cartões",
    "régua",
    "bancada",
    "asapy-inspired",
    "três resultados",
    "baseline",
    "papel experimental",
    "protocolo do a3",
    "ficha do a2",
    "a3 congelado",
    "investigação t",
)


def by_id(specs, item_id):
    return next(spec for spec in specs if spec.id == item_id)


def test_a1_has_the_9_fields_of_v1_0_with_unique_ids_checked_by_gate_1():
    assert [spec.id for spec in A1_FIELDS] == [f"A1.{i:02d}" for i in range(1, 10)]
    assert {(spec.artifact, spec.gate) for spec in A1_FIELDS} == {(Artifact.A1, 1)}


def test_card_has_the_10_fields_of_v1_0_tied_to_method_spec_roles_and_procedures():
    assert [spec.id for spec in CARD_FIELDS] == [f"A2.{i:02d}" for i in range(1, 11)]
    identifier, role = by_id(CARD_FIELDS, "A2.01"), by_id(CARD_FIELDS, "A2.02")
    card_keys = {spec.key for spec in CARD_FIELDS} | {part.key for part in identifier.parts}
    assert {f.name for f in fields(MethodSpec)} <= card_keys

    assert set(role.choices) == METHOD_ROLES
    assert validate_value(role, "candidato", justification="ok")[0].item == "A2.02"
    for name in PROCEDURES:
        assert validate_value(identifier, {"name": name, "label": "X"}, justification="ok") == ()
    (pending,) = validate_value(identifier, {"name": "t_test", "label": "X"}, justification="ok")
    assert pending.item == "A2.01" and "t_test" in pending.message


def test_u_view_has_28_items_without_u12_and_every_source_points_to_something_real():
    assert [item.id for item in U_ITEMS] == [f"U{i:02d}" for i in range(1, 29) if i != 12]
    card_keys = {spec.key for spec in CARD_FIELDS}
    config_keys = set(json.loads(REDUCED_CONFIG.read_text(encoding="utf-8")))
    protocol = {}
    for item in U_ITEMS:
        assert item.sources, item.id
        for source in item.sources:
            assert source.where, item.id
            if source.kind is Source.CARD:
                assert set(source.where) <= card_keys, item.id
            elif source.kind is Source.CODE_RULE:
                assert all(importlib.util.find_spec(module) for module in source.where), item.id
            elif source.kind is Source.EXECUTION:
                assert {re.split(r"[.\[]", path)[0] for path in source.where} <= config_keys
            elif source.kind is Source.PROTOCOL:
                protocol[item.id] = source.where
    assert protocol == {spec.id: (spec.key,) for spec in PROTOCOL_FIELDS}


def test_decisions_require_justification_and_automatic_fields_are_not_editable():
    for spec in ALL_FIELDS:
        assert spec.requires_justification == (spec.item_class is ItemClass.DECISION), spec.id
        assert spec.editable or spec.item_class in {ItemClass.AUTOMATIC, ItemClass.DERIVED}
    automatic = replace(A1_FIELDS[0], item_class=ItemClass.AUTOMATIC)
    assert not automatic.editable and not automatic.required
    assert validate_value(automatic, None) == ()

    estimand = by_id(A1_FIELDS, "A1.02")
    (pending,) = validate_value(estimand, "Média.")
    assert "justificativa" in pending.message
    assert validate_value(estimand, "Média.", justification="Meta do estudo.") == ()


def test_enum_value_outside_the_domain_gives_pending_with_item_and_section():
    compatibility = by_id(CARD_FIELDS, "A2.05")
    (pending,) = validate_value(compatibility, "talvez", justification="ok")
    assert (pending.item, pending.section) == ("A2.05", "§7.2, §8")
    assert "talvez" in pending.message


@pytest.mark.parametrize("value", [None, "", "   "])
def test_missing_required_value_gives_pending_without_raising(value):
    (pending,) = validate_value(by_id(A1_FIELDS, "A1.09"), value)
    assert pending.item == "A1.09" and pending.message.startswith("Falta preencher")
    assert len(validate_value(by_id(A1_FIELDS, "A1.07"), value)) == 2  # value and justification


@pytest.mark.parametrize(
    ("item_id", "value", "fragment"),
    [
        ("A1.07", {"n_min": True, "n_max": 300, "batch_size": 5, "checkpoints": "x"}, "Tamanho"),
        ("A1.07", {"n_min": 50, "n_max": 300, "batch_size": 5, "checkpoints": "x", "y": 1}, "y"),
        ("A1.07", {"n_min": 50, "n_max": 300, "batch_size": 5, "checkpoints": "x"}, "custo"),
        ("A1.04", {"scenario": "s", "inputs": "i", "sampling": "mc"}, "Modo"),
        ("A2.06", "sim", "booleano"),
        ("U08", [0, 1.5], "item 2"),
        ("U09", {"rtol": float("nan"), "atol": 1e-10}, "rtol"),
        ("U03", {"heavy_tail": " "}, "heavy_tail"),
        ("U27", [{"date": "2026-10-25", "change": "c", "reason": "r"}], "Decisão"),
    ],
)
def test_composite_values_report_the_failing_part(item_id, value, fragment):
    pendings = validate_value(by_id(ALL_FIELDS, item_id), value, justification="ok")
    assert any(fragment in pending.message for pending in pendings), pendings


def test_labels_and_help_use_glossary_terms():
    texts = [spec.label + " " + spec.help for spec in ALL_FIELDS]
    texts += [part.label for spec in ALL_FIELDS for part in spec.parts]
    texts += [json.dumps(spec.example, ensure_ascii=False) for spec in ALL_FIELDS]
    texts += [item.label for item in U_ITEMS]
    texts += [source.value for source in Source]
    for text in texts:
        assert not [term for term in REMOVED_TERMS if term in text.lower()], text


def test_form_labels_of_shared_items_start_with_the_name_of_their_contract_item():
    names = {item.id: item.label for item in U_ITEMS}
    for spec in PROTOCOL_FIELDS:
        assert spec.label.startswith(names[spec.id]), spec.id


def test_every_fuel_scenario_example_passes_its_own_validation():
    for spec in ALL_FIELDS:
        assert (
            validate_value(spec, spec.example, justification="Exemplo do consumo de combustível.")
            == ()
        )


def test_editable_parameters_of_chow_robbins_leave_out_the_derived_half_width():
    parts = {part.key: part.field_type for part in parameter_parts("chow_robbins")}
    assert parts == {"pilot_size": FieldType.INTEGER, "confidence_level": FieldType.NUMBER}


def test_fixed_budget_has_no_editable_parameter_because_sample_count_is_n_max():
    assert parameter_parts("fixed_budget") == ()


def test_missing_values_name_the_whole_value_a_part_or_the_justification():
    budget = by_id(A1_FIELDS, "A1.07")
    assert missing_values(budget, None, None) == (
        MissingValue("A1.07"),
        MissingValue("A1.07", justification=True),
    )
    partial = {"n_min": 50, "n_max": 300, "batch_size": 5, "checkpoints": " "}
    assert missing_values(budget, partial, "ok") == (
        MissingValue("A1.07", "checkpoints"),
        MissingValue("A1.07", "cost_unit"),
    )


def test_a_parameter_with_a_default_is_optional_and_never_missing():
    parts = {part.key: part.required for part in parameter_parts("chow_robbins")}
    assert parts == {"pilot_size": True, "confidence_level": False}
    spec = replace(by_id(CARD_FIELDS, "A2.04"), parts=parameter_parts("chow_robbins"))
    assert missing_values(spec, None, "ok") == (MissingValue("A2.04"),)
    assert missing_values(spec, {"pilot_size": 50}, "ok") == ()
    fixed = replace(spec, parts=parameter_parts("fixed_budget"))  # no editable parameter
    assert missing_values(fixed, None, "ok") == ()
