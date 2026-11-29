import json
from pathlib import Path

import pytest

from sandbox_aero.study.config import parse_study_config
from sandbox_aero.study.paired_campaign import prepare_methods
from sandbox_aero.study.protocol_registry import export_a3_config, load_registry
from sandbox_aero.study.protocol_schema import (
    A1_FIELDS,
    CARD_FIELDS,
    PROTOCOL_FIELDS,
    validate_value,
)

ROOT = Path(__file__).parents[2]
SCENARIO_01 = ROOT / "examples" / "estudo-cenario-01.json"
DEMONSTRATION = ROOT / "examples" / "estudo-demonstracao.json"
FROZEN_CONFIG = ROOT / "methodology" / "fuel-route" / "a3-campanha-principal-config.json"


def c02_reason_stem(config):
    """Remove the C02 exclusion reason and return its text before the parenthesis.

    The frozen contract ends that reason by citing an internal working document; the example
    ends it with the date of the author decision. The text before the parenthesis must agree.
    """
    (c02,) = config["excluded_methods"]
    return c02.pop("reason").partition(" (")[0]


def seed_purposes(registry):
    execution = registry["a3"]["execucao"]
    plan = execution["reference_plan"]
    return {plan["preliminary_purpose"], plan["final_purpose"], execution["campaigns"]["purpose"]}


@pytest.mark.parametrize("path", [SCENARIO_01, DEMONSTRATION], ids=["cenario-01", "demonstracao"])
def test_example_loads_with_every_schema_field_valid_and_justified(path):
    registry = load_registry(path)
    sections = [(A1_FIELDS, registry["a1"]), (PROTOCOL_FIELDS, registry["a3"]["protocolo"])]
    sections += [(CARD_FIELDS, card) for card in registry["a2"]["metodos"]]

    pendings = [
        pending
        for specs, section in sections
        for spec in specs
        for pending in validate_value(
            spec, section[spec.key], justification=section["justificativas"].get(spec.key)
        )
    ]

    assert pendings == []


def test_scenario_01_exports_the_configuration_frozen_on_2026_10_20():
    frozen = json.loads(FROZEN_CONFIG.read_text(encoding="utf-8"))
    del frozen["status"]
    exported = export_a3_config(load_registry(SCENARIO_01))

    assert c02_reason_stem(exported) == c02_reason_stem(frozen)
    assert exported == frozen


def test_demonstration_with_a_reference_is_accepted_and_prepares_its_methods():
    exported = export_a3_config(load_registry(DEMONSTRATION))
    (nominal,) = exported["conditions"]
    assert nominal["reference"] is None  # screen T4 runs the reference in the flow
    nominal["reference"] = {"value": 1100.0, "source": "test value", "summary_sha256": None}

    config = parse_study_config(exported)
    prepared = {m.spec.label: m.settings for m in prepare_methods(config, config.conditions[0])}

    assert list(prepared) == ["C03", "Naive", "AsaPy-i", "Fixed"]
    assert prepared["C03"].absolute_half_width == pytest.approx(0.04 * 1100.0)
    assert prepared["Fixed"].sample_count == 150


def test_demonstration_seed_purposes_are_new_and_differ_from_scenario_01():
    scenario_01, demonstration = load_registry(SCENARIO_01), load_registry(DEMONSTRATION)
    used_in_scenario_01 = seed_purposes(scenario_01) | set(
        scenario_01["a3"]["protocolo"]["used_seed_purposes"]
    )

    assert seed_purposes(demonstration).isdisjoint(used_in_scenario_01)
    assert seed_purposes(demonstration).isdisjoint(
        demonstration["a3"]["protocolo"]["used_seed_purposes"]
    )
