"""The A3 configs of the final rounds must state what the decisions of 2026-10-30 fixed."""

from pathlib import Path

import pytest

from sandbox_aero.study.config import load_study_config

METHODOLOGY = Path(__file__).parents[2] / "methodology"
CONFIGS = {
    "fuel-route/a3-rodada-final-config.json": ("route", (0, 1, 2), 0.02, 0.001),
    "air-engagement/a3-rodada-final-config.json": ("engagement", (10,), 0.05, 0.0025),
    "air-engagement/a3-rodada-final-tempo-abate-config.json": ("engagement", (10,), 0.05, 0.0025),
    "radar-detection/a3-rodada-final-config.json": ("radar", (20,), 0.02, 0.001),
}


@pytest.mark.parametrize("name,expected", CONFIGS.items())
def test_final_config_follows_the_decisions(name, expected):
    kind, indexes, precision, reference_target = expected
    config = load_study_config(METHODOLOGY / name)
    assert config.master_seed == 20261030
    assert config.scenario.kind == kind
    assert tuple(c.index for c in config.conditions) == indexes
    assert config.campaign_count == 2540
    assert config.rules.relative_precision == precision
    assert config.reference_plan.relative_half_width_target == reference_target
    assert config.reference_plan.confidence_level == 0.99
    asapy = next(m for m in config.methods if m.name == "asapy_basic_stop")
    assert (asapy.eligible_for_a5, asapy.parameters["asapy_threshold"]) == (False, 0.02)
    assert "n_min" not in asapy.parameters
    assert "asapy_relative_change" not in {m.name for m in config.methods}
    assert len(config.methods) == 11
    assert [m.name for m in config.excluded_methods] == ["sts_relative"]
    for method in config.methods:
        parameters = method.parameters
        if "relative_epsilon" in parameters:
            assert parameters["relative_epsilon"] == precision
        if "relative_width" in parameters:
            assert parameters["relative_width"] == pytest.approx(2 * precision)


def test_both_engagement_configs_differ_only_in_the_response():
    first = load_study_config(METHODOLOGY / "air-engagement/a3-rodada-final-config.json")
    second = load_study_config(
        METHODOLOGY / "air-engagement/a3-rodada-final-tempo-abate-config.json"
    )
    assert (first.scenario.response, second.scenario.response) == (
        "first_miss_m",
        "time_to_kill_s",
    )
    assert first.methods == second.methods
    assert first.reference_plan == second.reference_plan
    # Same condition identity and n_max, but each output has its own reference r.
    (first_condition,) = first.conditions
    (second_condition,) = second.conditions
    assert (first_condition.name, first_condition.index, first_condition.n_max) == (
        second_condition.name,
        second_condition.index,
        second_condition.n_max,
    )
    assert first_condition.reference.value != second_condition.reference.value


def test_n_max_of_each_scenario():
    n_max = {
        name: tuple(c.n_max for c in load_study_config(METHODOLOGY / name).conditions)
        for name in CONFIGS
    }
    assert list(n_max.values()) == [(300, 800, 300), (145,), (145,), (160,)]
