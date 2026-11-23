from copy import deepcopy
from pathlib import Path

import pytest

from sandbox_aero.study.config import parse_study_config
from sandbox_aero.study.monte_carlo_precision import wilson_interval
from sandbox_aero.study.paired_campaign import prepare_methods
from sandbox_aero.study.protocol_gates import (
    check_gate1,
    check_gate2,
    check_gate3,
    inconclusive_possible,
    max_band_width,
    meets_campaign_count_rule,
    required_fields,
    stable_campaign_count,
)
from sandbox_aero.study.protocol_registry import (
    export_a3_config,
    load_registry,
    new_card,
    new_registry,
)
from sandbox_aero.study.protocol_schema import MISSING, PROTOCOL_FIELDS, Artifact, SettingGap
from sandbox_aero.study.requirement_rules import RateRequirement

ROOT = Path(__file__).parents[2]
SCENARIO_01 = ROOT / "examples" / "estudo-cenario-01.json"
DEMONSTRATION = ROOT / "examples" / "estudo-demonstracao.json"
ACCURACY = RateRequirement(target=0.95, tolerance=0.93)
CONFIDENCE = 0.95


@pytest.fixture
def scenario_01():
    return load_registry(SCENARIO_01)


def items(pendings):
    return [pending.item for pending in pendings]


def card(registry, label):
    return next(c for c in registry["a2"]["metodos"] if c["identifier"]["label"] == label)


# Campaign count rule (docs/decisions/2026-10-19-numero-de-campanhas.md)


def test_campaign_count_rule_matches_the_decision_numbers():
    assert meets_campaign_count_rule(2540, ACCURACY, CONFIDENCE)
    assert max_band_width(2540, ACCURACY, CONFIDENCE) == pytest.approx(0.01983, abs=5e-6)
    assert not inconclusive_possible(2400, ACCURACY, CONFIDENCE)
    assert max_band_width(2400, ACCURACY, CONFIDENCE) >= 0.02  # 2.400 fails only (b)
    assert not meets_campaign_count_rule(2400, ACCURACY, CONFIDENCE)
    assert inconclusive_possible(2145, ACCURACY, CONFIDENCE)
    assert not inconclusive_possible(2146, ACCURACY, CONFIDENCE)  # (a) holds from 2.146
    assert not meets_campaign_count_rule(2146, ACCURACY, CONFIDENCE)  # (b) does not


def test_stable_campaign_count_is_2505_and_2498_is_isolated():
    assert stable_campaign_count(ACCURACY, CONFIDENCE, horizon=3000) == 2505
    assert meets_campaign_count_rule(2498, ACCURACY, CONFIDENCE)
    assert not meets_campaign_count_rule(2504, ACCURACY, CONFIDENCE)
    assert stable_campaign_count(ACCURACY, CONFIDENCE, horizon=2504) is None


@pytest.mark.parametrize(
    "requirement",
    [ACCURACY, RateRequirement(0.95, 0.85), RateRequirement(0.6, 0.4)],
    ids=["95-93", "95-85", "band-across-half"],
)
def test_rule_shortcuts_equal_the_definition_over_every_success_count(requirement):
    m, t = requirement.target, requirement.tolerance
    for count in range(1, 260):
        bounds = [wilson_interval(k, count, CONFIDENCE) for k in range(count + 1)]
        band = [up - lo for k, (lo, up) in enumerate(bounds) if t <= k / count <= m]
        expected_width = max(band, default=None)

        assert inconclusive_possible(count, requirement, CONFIDENCE) == any(
            lo < t and up >= m for lo, up in bounds
        )
        assert max_band_width(count, requirement, CONFIDENCE) == pytest.approx(expected_width)


# Gate 1


def test_gate1_without_cost_unit_reports_g1_08_with_the_v1_0_section(scenario_01):
    scenario_01["a1"]["budget"]["cost_unit"] = None

    (pending,) = check_gate1(scenario_01)

    assert pending.item == "G1.08"
    assert pending.message == "Orçamento: falta preencher a unidade de custo."  # no item code
    assert pending.section == "§8, §7.1"
    assert pending.field == "A1.07"  # the field that clears the pending


def test_each_gate_1_and_gate_2_pending_names_the_field_that_clears_it():
    registry = new_registry()
    registry["a2"]["metodos"] = [new_card()]
    pendings = (*check_gate1(registry), *check_gate2(registry))
    a1_ids = {f"A1.{n:02d}" for n in range(1, 10)}
    card_ids = {f"A2.{n:02d}" for n in range(1, 11)}
    assert {pending.field for pending in check_gate1(registry)} <= a1_ids
    assert all(pending.field in a1_ids | card_ids for pending in pendings)


def test_gate1_reports_the_budget_when_n_min_exceeds_n_max_or_the_batch_is_empty(scenario_01):
    scenario_01["a1"]["budget"].update(n_min=400, n_max=300, batch_size=0)

    pendings = check_gate1(scenario_01)

    assert items(pendings) == ["G1.07", "G1.07"]
    assert "tamanho mínimo (400)" in pendings[0].message
    assert "teto de execuções (300)" in pendings[0].message
    assert "lote" in pendings[1].message


def test_gate1_reports_a_mode_outside_the_two_modes_only_as_g1_06(scenario_01):
    scenario_01["a1"]["evaluated_condition"]["mode"] = "grid"

    assert items(check_gate1(scenario_01)) == ["G1.06"]


def test_gate1_on_a_new_registry_reports_each_of_the_ten_items():
    pendings = check_gate1(new_registry())

    assert sorted(set(items(pendings))) == [f"G1.{n:02d}" for n in range(1, 11)]
    assert all(pending.section.startswith("§8") for pending in pendings)


# Gate 2


def test_gate2_eligible_card_without_compatibility_justification_reports_a2_05(scenario_01):
    del card(scenario_01, "C03")["justificativas"]["compatibility"]

    pendings = check_gate2(scenario_01)

    assert "A2.05" in items(pendings)
    assert all(p.message.startswith("C03:") for p in pendings if p.item == "A2.05")


def test_gate2_role_outside_method_roles_reports_a2_02(scenario_01):
    card(scenario_01, "C03")["role"] = "candidato"

    (pending,) = check_gate2(scenario_01)

    assert pending.item == "A2.02"
    assert "candidato" in pending.message


def test_gate2_reports_an_excluded_card_without_role(scenario_01):
    card(scenario_01, "C02")["role"] = None  # export gives role None and no method

    assert items(check_gate2(scenario_01)) == ["A2.02"]


def test_gate2_uncertain_compatibility_needs_the_a3_hypothesis(scenario_01):
    card(scenario_01, "C03")["justificativas"]["compatibility"] = "Pressupostos plausíveis."

    assert items(check_gate2(scenario_01)) == ["G2.05"]


def test_gate2_different_terminal_objectives_need_a_justification(scenario_01):
    del card(scenario_01, "AsaPy-inspired")["justificativas"]["terminal_objective"]

    pendings = check_gate2(scenario_01)

    assert items(pendings) == ["A2.03", "G2.C1"]
    assert "AsaPy-inspired" in pendings[1].message


def test_gate2_incompatible_card_needs_a_reason_and_eligibility(scenario_01):
    excluded = card(scenario_01, "C02")
    del excluded["justificativas"]["compatibility"]
    assert items(check_gate2(scenario_01)) == ["A2.05"]

    excluded["justificativas"]["compatibility"] = "Precisa de cerca de 733 execuções."
    excluded["eligible_for_a5"] = False
    (pending,) = check_gate2(scenario_01)
    assert pending.item == "A2.05" and "elegível" in pending.message


def test_gate2_without_cards_reports_the_a2():
    assert items(check_gate2(new_registry())) == ["A2"]


# Gate 3


def test_gate3_condition_without_reference_reports_u01_with_the_condition(scenario_01):
    scenario_01["a3"]["execucao"]["conditions"][1]["reference"] = None

    (pending,) = check_gate3(scenario_01)

    assert pending.item == "U01"
    assert "heavy_tail" in pending.message
    assert pending.section == "§7.3, §10"


def test_gate3_campaign_count_below_the_minimum_reports_u14_with_the_minimum(scenario_01):
    scenario_01["a3"]["execucao"]["campaigns"]["count"] = 2400

    (pending,) = check_gate3(scenario_01)

    assert pending.item == "U14"
    assert "2.400" in pending.message and "2.505" in pending.message
    assert pending.section == "§7.3, §10"


def test_gate3_invalid_method_parameter_reports_u06_with_the_prepare_methods_message(
    scenario_01,
):
    card(scenario_01, "C03")["parameters"]["confidence_level"] = 1.5
    config = parse_study_config(export_a3_config(scenario_01))
    with pytest.raises(ValueError) as error:
        prepare_methods(config, config.conditions[0])

    pendings = check_gate3(scenario_01)

    assert items(pendings) == ["U06", "U06", "U06"]  # one per condition
    assert all(p.message.startswith("C03") and p.field == "A2.04" for p in pendings)
    # The technical text stays apart from the message, for the expert.
    assert all(str(error.value) not in p.message and str(error.value) in p.detail for p in pendings)


def test_gate3_names_a_missing_method_parameter_before_building_the_procedure(scenario_01):
    del card(scenario_01, "C03")["parameters"]["pilot_size"]

    (pending,) = [p for p in check_gate3(scenario_01) if p.item == "U06"]

    assert pending.message == "C03: faltam parâmetros do método (pilot_size)."
    assert pending.gaps == (SettingGap("parameters", "pilot_size", MISSING, "C03"),)


def test_gate3_incomplete_configuration_names_each_gap_without_a_technical_error(scenario_01):
    del scenario_01["a3"]["execucao"]["scenario"]

    (pending,) = check_gate3(scenario_01)

    assert (pending.item, pending.field) == ("A3", "scenario")
    assert "Error" not in pending.message and not pending.detail
    assert SettingGap("scenario", "altitude_range_ft", MISSING) in pending.gaps


def test_gate3_refused_value_gives_a_plain_message_and_keeps_the_detail_apart(scenario_01):
    scenario_01["a3"]["execucao"]["requirements"]["S1"]["tolerance"] = 0.99  # above the target

    (pending,) = check_gate3(scenario_01)

    assert pending.message.startswith("O HaltSim recusou um valor da configuração")
    assert "tolerance must not exceed target" in pending.detail


def test_required_fields_follow_the_gate_checks(scenario_01):
    assert required_fields(Artifact.A1, {}) == {f"A1.{n:02d}" for n in range(1, 10)}
    sheet = card(scenario_01, "C03")
    eligible = required_fields(Artifact.A2, sheet)
    assert eligible == {"A2.01", "A2.02", "A2.03", "A2.04", "A2.05", "A2.06"}
    assert "A2.05" not in required_fields(Artifact.A2, {**sheet, "eligible_for_a5": False})
    assert not {"A2.07", "A2.08", "A2.09", "A2.10"} & eligible  # descriptive fields
    assert required_fields(Artifact.A3, {}) == {spec.id for spec in PROTOCOL_FIELDS}
    # The required set is what the checks report on an empty registry.
    assert {p.field for p in check_gate1(new_registry())} == required_fields(Artifact.A1, {})


def test_gate3_reports_expectation_adverse_assumption_and_reused_seed(scenario_01):
    protocol = scenario_01["a3"]["protocolo"]
    del protocol["prior_expectations"]["Naive"]["dependence"]
    protocol["adverse_assumptions"]["heavy_tail"] = " "
    protocol["used_seed_purposes"].append(3)

    pendings = check_gate3(scenario_01)

    assert sorted(items(pendings)) == ["U03", "U08", "U26"]
    expectation = next(p for p in pendings if p.item == "U26")
    assert "Naive" in expectation.message and "dependence" in expectation.message


def test_gate3_on_a_new_registry_reports_pendings_without_failing():
    pendings = check_gate3(new_registry())

    assert "A3" in items(pendings) and "U14" not in items(pendings)
    assert all(pending.section.startswith("§7.3") for pending in pendings)


def test_checks_do_not_change_the_registry(scenario_01):
    scenario_01["a3"]["execucao"]["campaigns"]["count"] = 2400
    before = deepcopy(scenario_01)

    for check in (check_gate1, check_gate2, check_gate3):
        check(scenario_01)

    assert scenario_01 == before


# Acceptance with the examples (task 04)


def test_scenario_01_passes_the_three_gates(scenario_01):
    assert check_gate1(scenario_01) == check_gate2(scenario_01) == check_gate3(scenario_01) == ()


def test_demonstration_passes_gates_1_and_2_and_gate_3_misses_only_the_reference():
    registry = load_registry(DEMONSTRATION)

    assert check_gate1(registry) == check_gate2(registry) == ()
    assert items(check_gate3(registry)) == ["U01"]
