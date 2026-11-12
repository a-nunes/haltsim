import json
from pathlib import Path

import pytest

from sandbox_aero.study.conditioned_route import StudyScenario
from sandbox_aero.study.config import SCENARIO_PARSERS, parse_study_config
from sandbox_aero.study.engagement_adapter import EngagementScenario
from sandbox_aero.study.execution_completeness import setting_gaps
from sandbox_aero.study.protocol_registry import (
    export_a3_config,
    load_registry,
    new_registry,
    save_registry,
)
from sandbox_aero.study.protocol_schema import (
    INVALID,
    MISSING,
    NOMINAL,
    SCENARIO_KIND_PARTS,
    SettingGap,
    condition_kinds,
    scenario_parts,
)
from sandbox_aero.study.radar_adapter import RadarScenario

ROOT = Path(__file__).parents[2]
DEMO = ROOT / "examples" / "estudo-demonstracao.json"
METHODOLOGY = ROOT / "methodology"
# One valid value per scenario key, as the form would save it.
FORM_VALUES = {
    "label": "teste",
    "altitude_range_ft": [10_000.0, 35_000.0],
    "speed_range_kt": [350.0, 550.0],
    "sampling_method": "mc",
    "route_distance_nm": 150.0,
    "wind_mean_kt": 0.0,
    "wind_standard_deviation_kt": 20.0,
    "noise_sigma": 0.03,
    "response": "first_miss_m",
    "rcs_range_m2": [1.0, 10.0],
}
SCENARIO_CLASSES = {
    "route": StudyScenario,
    "engagement": EngagementScenario,
    "radar": RadarScenario,
}
NOMINAL_WITH_R = {
    "name": "nominal",
    "index": 0,
    "n_max": 150,
    "model": {"kind": "nominal"},
    "reference": {"value": 18.4, "source": "teste", "summary_sha256": None},
}


def form_scenario(kind):
    return {
        part.key: kind if part.key == "kind" else FORM_VALUES[part.key]
        for part in scenario_parts(kind)
    }


def test_every_scenario_kind_of_the_parser_has_form_parts_and_the_reverse():
    assert set(SCENARIO_PARSERS) == set(SCENARIO_KIND_PARTS)


@pytest.mark.parametrize("kind", sorted(SCENARIO_KIND_PARTS))
def test_a_study_saved_from_the_form_parts_of_each_kind_parses(kind, tmp_path):
    registry = load_registry(DEMO)
    registry["a3"]["execucao"]["scenario"] = form_scenario(kind)
    registry["a3"]["execucao"]["conditions"] = [NOMINAL_WITH_R]
    save_registry(registry, tmp_path / "estudo.json")  # the registry accepts every key
    assert setting_gaps(registry["a3"]["execucao"]) == ()
    config = parse_study_config(export_a3_config(registry))
    assert isinstance(config.scenario, SCENARIO_CLASSES[kind])


@pytest.mark.parametrize(
    "path",
    [
        "air-engagement/a3-rodada-final-config.json",
        "air-engagement/a3-rodada-final-tempo-abate-config.json",
        "radar-detection/a3-rodada-final-config.json",
    ],
)
def test_the_form_parts_match_the_keys_of_the_final_round_configurations(path):
    scenario = json.loads((METHODOLOGY / path).read_text())["scenario"]
    assert {part.key for part in scenario_parts(scenario["kind"])} == set(scenario)


def test_engagement_and_radar_offer_only_the_nominal_condition():
    assert condition_kinds("engagement") == condition_kinds("radar") == (NOMINAL,)
    assert {"nominal", "heavy_tail", "day_factor"} == set(condition_kinds("route"))
    execution = load_registry(DEMO)["a3"]["execucao"]
    execution["scenario"] = form_scenario("radar")
    execution["conditions"][0]["model"] = {
        "kind": "heavy_tail",
        "event_probability": 0.05,
        "event_wind_mean_kt": -200.0,
        "event_wind_standard_deviation_kt": 30.0,
    }
    assert setting_gaps(execution) == (SettingGap("conditions", "kind", INVALID, "1"),)


def test_a_new_study_names_each_missing_section_before_parsing():
    gaps = setting_gaps(new_registry()["a3"]["execucao"])
    assert SettingGap("scenario", "kind", MISSING) in gaps
    assert SettingGap("conditions", "conditions", MISSING) in gaps
    assert SettingGap("requirements", "target", MISSING, "S1") in gaps
    assert SettingGap("execution", "master_seed", MISSING) in gaps
    assert setting_gaps(load_registry(DEMO)["a3"]["execucao"]) == ()  # an older route study


def test_missing_and_malformed_ranges_are_gaps_of_the_scenario():
    execution = load_registry(DEMO)["a3"]["execucao"]
    del execution["scenario"]["altitude_range_ft"]
    execution["scenario"]["speed_range_kt"] = None
    assert setting_gaps(execution) == (
        SettingGap("scenario", "altitude_range_ft", MISSING),
        SettingGap("scenario", "speed_range_kt", MISSING),
    )
    for value in ([350.0], [550.0, 350.0], ["a", 1.0]):
        execution["scenario"]["altitude_range_ft"] = [10_000.0, 35_000.0]
        execution["scenario"]["speed_range_kt"] = value
        assert setting_gaps(execution) == (SettingGap("scenario", "speed_range_kt", INVALID),)
