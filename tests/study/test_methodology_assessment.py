from pathlib import Path

from sandbox_aero.study.adequacy import ADEQUATE, INADEQUATE
from sandbox_aero.study.config import load_study_config
from sandbox_aero.study.methodology_assessment import assess_methodology

CONFIG = Path(__file__).parents[1] / "fixtures" / "study-config-reduced.json"


def method(name, *, s1, accuracy, total, state, s2=1.0):
    rates = {"S1": s1, "S2": s2, "accuracy": accuracy}
    return {
        "name": name,
        "eligible_for_a5": True,
        "technically_valid": True,
        "requirements": {k: {"rate": v} for k, v in rates.items()},
        "cost": {"total": total, "mean": {"mean": total / 10}},
        "a5": {"state": state},
    }


def condition(name, index, methods, winners):
    return {
        "condition": name,
        "index": index,
        "methods": methods,
        "selection": {"winners": winners},
    }


def test_practices_and_ablation_pieces_record_choice_error_and_cost():
    config = load_study_config(CONFIG)
    nominal = [
        method("chow_robbins", s1=1.0, accuracy=0.95, total=2400, state=ADEQUATE),
        method("steland_chang", s1=0.92, accuracy=0.935, total=2300, state=INADEQUATE),
        method("asapy_relative_change", s1=1.0, accuracy=0.70, total=500, state=INADEQUATE),
    ]
    heavy = [
        method("chow_robbins", s1=1.0, accuracy=0.90, total=6000, state=INADEQUATE),
        method("steland_chang", s1=0.80, accuracy=0.96, total=4000, state=INADEQUATE),
        method("asapy_relative_change", s1=1.0, accuracy=0.60, total=600, state=INADEQUATE),
    ]
    evaluation = {
        "conditions": [
            condition("nominal", 0, nominal, ["chow_robbins"]),
            condition("heavy_tail", 1, heavy, []),
        ]
    }
    result = assess_methodology(config, evaluation)["conditions"]
    nominal_result, heavy_result = result["nominal"], result["heavy_tail"]
    assert nominal_result["methodology"]["recommendation"] == ["chow_robbins"]
    assert nominal_result["methodology"]["error"] is False
    assert nominal_result["practice_asapy_always"]["error"] is True
    # AsaPy-i is excluded: the cheapest statistical criterion with S1 >= 90% wins.
    assert nominal_result["practice_trust_the_criterion"]["recommendation"] == ["steland_chang"]
    # Point estimates: steland_chang meets S1 (0.92 >= 0.90) and the tolerated limit τ of
    # accuracy (0.935 >= 0.93).
    assert nominal_result["ablation_without_wilson"]["recommendation"] == ["steland_chang"]
    assert nominal_result["ablation_without_s_before_p"]["mean_costs"] == {
        "asapy_relative_change": 50.0
    }
    assert heavy_result["methodology"]["recommendation"] == []
    assert heavy_result["methodology"]["error"] is None
    carried = heavy_result["ablation_without_adverse_conditions"]
    assert (carried["recommendation"], carried["error"]) == (["chow_robbins"], True)


def test_real_asapy_stays_practice_one_without_entering_the_eligible_set():
    config = load_study_config(CONFIG)
    asapy = method("asapy_basic_stop", s1=1.0, accuracy=0.60, total=100, state=None)
    asapy["eligible_for_a5"] = False
    methods = [
        method("chow_robbins", s1=1.0, accuracy=0.95, total=2400, state=ADEQUATE),
        asapy,
    ]
    evaluation = {"conditions": [condition("nominal", 10, methods, ["chow_robbins"])]}
    result = assess_methodology(config, evaluation)["conditions"]["nominal"]
    assert result["practice_asapy_always"]["recommendation"] == ["asapy_basic_stop"]
    assert result["practice_asapy_always"]["error"] is True
    assert result["practice_trust_the_criterion"]["recommendation"] == ["chow_robbins"]
    assert result["ablation_without_s_before_p"]["recommendation"] == ["chow_robbins"]
    assert result["ablation_without_adverse_conditions"]["applicable"] is False
