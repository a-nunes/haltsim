from pathlib import Path

import pytest

from sandbox_aero.study.execution_completeness import setting_gaps
from sandbox_aero.study.protocol_derived import AFTER_REFERENCE, derived_values
from sandbox_aero.study.protocol_gates import CONFIG_ERRORS, check_gate3, precheck_gate3
from sandbox_aero.study.protocol_registry import item_values, load_registry, new_registry
from sandbox_aero.study.protocol_schema import U_ITEMS

ROOT = Path(__file__).parents[2]
SCENARIO_01 = ROOT / "examples" / "estudo-cenario-01.json"
DEMONSTRATION = ROOT / "examples" / "estudo-demonstracao.json"
NOMINAL_R = 1114.6116506227847
U = {item.id: item for item in U_ITEMS}


@pytest.fixture
def scenario_01():
    return load_registry(SCENARIO_01)


def value(values, name):
    return next(v for v in values if v.name == name)


def test_scenario_01_nominal_d_and_s2_bound_come_with_rule_and_inputs(scenario_01):
    values = derived_values(scenario_01)

    d = value(values, "Semi-largura alvo d, condição nominal")
    bound = value(values, "Limite de aceitação da incerteza declarada, condição nominal")
    assert d.value == pytest.approx(0.02 * NOMINAL_R) == pytest.approx(22.29, abs=0.01)
    assert (d.rule, d.inputs["r"]) == ("d = ε·r", NOMINAL_R)
    assert bound.value == pytest.approx(d.value * 1.02) == pytest.approx(22.74, abs=0.01)
    assert bound.inputs["d"] == d.value


def test_scenario_01_minimum_campaign_count_is_2505_and_2540_meets_the_rule(scenario_01):
    values = derived_values(scenario_01)

    minimum = value(values, "Número mínimo de campanhas (accuracy)")
    configured = value(values, "campaigns.count cumpre a regra (accuracy)")
    assert (minimum.item, minimum.value) == ("U14", 2505)
    assert (configured.inputs["campaigns.count"], configured.value) == (2540, True)
    assert "U14" not in [pending.item for pending in check_gate3(scenario_01)]
    # S1 and S2 have a single threshold: the campaign count rule does not cover them.
    assert not any("(S1)" in v.name or "(S2)" in v.name for v in values)


def test_comparison_set_and_cost_status_of_scenario_01(scenario_01):
    values = derived_values(scenario_01)

    comparison = value(values, "Conjunto de comparação").value
    assert len(comparison) == 10 and "C02" not in comparison and "Fixed" not in comparison
    assert value(values, "cost_status").value == "realized"


def test_condition_without_reference_gives_d_after_the_reference_without_error():
    registry = load_registry(DEMONSTRATION)  # its nominal condition has no r yet

    values = derived_values(registry)

    assert value(values, "Semi-largura alvo d, condição nominal").value == AFTER_REFERENCE
    assert (
        value(values, "Limite de aceitação da incerteza declarada, condição nominal").value
        == AFTER_REFERENCE
    )


def test_precheck_leaves_out_only_the_missing_references():
    registry = load_registry(DEMONSTRATION)

    assert [pending.item for pending in check_gate3(registry)] == ["U01"]
    assert precheck_gate3(registry) == ()
    registry["a3"]["execucao"]["campaigns"]["count"] = 100
    assert [pending.item for pending in precheck_gate3(registry)] == ["U14"]


def test_an_incomplete_configuration_has_gaps_and_no_derived_values():
    registry = new_registry()
    assert setting_gaps(registry["a3"]["execucao"])  # the screen names these first
    with pytest.raises(CONFIG_ERRORS):
        derived_values(registry)


def test_item_values_resolve_the_sources_and_leave_out_blank_values(scenario_01):
    u01 = item_values(scenario_01, U["U01"])
    assert [r["value"] for r in u01["conditions[].reference"]][0] == NOMINAL_R
    assert set(u01) == {"conditions[].reference", "reference_plan", "reference_sufficiency"}
    assert item_values(scenario_01, U["U05"])["role"]["C03"] == "candidate"
    assert item_values(scenario_01, U["U20"]) == {}  # a code rule has no registry value
    empty = new_registry()
    assert item_values(empty, U["U02"]) == item_values(empty, U["U01"]) == {}
    assert item_values(load_registry(DEMONSTRATION), U["U27"]) == {"amendments": []}
