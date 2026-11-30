import pytest

from sandbox_aero.study.adequacy import (
    ADEQUATE,
    INADEQUATE,
    INCOMPATIBLE,
    INSUFFICIENT_EVIDENCE,
    RECOMMENDED_ACTION,
    SelectionCandidate,
    decide_a5,
    select_conditionally,
    tolerance_caveat,
)
from sandbox_aero.study.campaign_events import EventRule, MethodRecord, score_campaign
from sandbox_aero.study.requirement_rules import (
    FAILS,
    INCONCLUSIVE,
    MEETS,
    MEETS_WITH_TOLERANCE,
    RateRequirement,
)

ACCURACY = RateRequirement(target=0.95, tolerance=0.93)


def decide(**requirements):
    return decide_a5(
        eligible=True,
        compatible=True,
        technically_valid=True,
        requirements=requirements,
        accuracy=ACCURACY,
    )


def test_four_a5_states_and_fixed_action_map():
    adequate = decide(S1=MEETS, S2=MEETS, accuracy=MEETS)
    assert (adequate.state, adequate.limitations) == (ADEQUATE, ())
    tolerated = decide(S1=MEETS, S2=MEETS, accuracy=MEETS_WITH_TOLERANCE)
    caveat = "exatidão entre 93% e 95%, abaixo do nível nominal"
    assert (tolerated.state, tolerated.limitations) == (ADEQUATE, (caveat,))
    assert decide(S1=MEETS, S2=FAILS, accuracy=MEETS).state == INADEQUATE
    assert decide(S1=INCONCLUSIVE, S2=MEETS, accuracy=MEETS).state == INSUFFICIENT_EVIDENCE
    incompatible = decide_a5(
        eligible=True, compatible=False, technically_valid=True, requirements={}
    )
    assert incompatible.state == INCOMPATIBLE
    assert RECOMMENDED_ACTION == {
        ADEQUATE: "adotar, sob as condições avaliadas",
        INADEQUATE: "rejeitar, para este perfil",
        INSUFFICIENT_EVIDENCE: "investigar",
        INCOMPATIBLE: "rejeitar, para este perfil",
    }
    assert tolerated.recommended_action == RECOMMENDED_ACTION[ADEQUATE]
    assert incompatible.recommended_action == "rejeitar, para este perfil"


def test_the_caveat_uses_the_tolerated_limit_and_the_target_of_the_contract():
    assert tolerance_caveat(ACCURACY) == "exatidão entre 93% e 95%, abaixo do nível nominal"
    other = RateRequirement(target=0.9, tolerance=0.875)
    assert tolerance_caveat(other) == "exatidão entre 87,5% e 90%, abaixo do nível nominal"
    decision = decide_a5(
        eligible=True,
        compatible=True,
        technically_valid=True,
        requirements={"S1": MEETS, "S2": MEETS, "accuracy": MEETS_WITH_TOLERANCE},
        accuracy=other,
    )
    assert decision.limitations == ("exatidão entre 87,5% e 90%, abaixo do nível nominal",)
    with pytest.raises(ValueError, match="accuracy requirement"):
        decide_a5(
            eligible=True,
            compatible=True,
            technically_valid=True,
            requirements={"accuracy": MEETS_WITH_TOLERANCE},
        )


def test_the_caveat_is_given_only_when_accuracy_is_between_the_tolerated_limit_and_the_target():
    caveat = ("exatidão entre 93% e 95%, abaixo do nível nominal",)
    assert decide(S1=MEETS, S2=MEETS, accuracy=MEETS_WITH_TOLERANCE).limitations == caveat
    assert decide(S1=MEETS, S2=MEETS, accuracy=MEETS).limitations == ()
    # A requirement other than accuracy in its own band does not give the accuracy caveat.
    other = decide(S1=MEETS_WITH_TOLERANCE, S2=MEETS, accuracy=MEETS)
    assert (other.state, other.limitations) == (ADEQUATE, ())
    # No caveat when the declaration is not adequate.
    assert decide(S1=FAILS, S2=MEETS, accuracy=MEETS_WITH_TOLERANCE).limitations == ()


def test_no_a5_outside_scope_or_with_technical_failure():
    assert (
        decide_a5(eligible=False, compatible=True, technically_valid=True, requirements={}).state
        is None
    )
    invalid = decide_a5(
        eligible=True, compatible=True, technically_valid=False, requirements={"S1": MEETS}
    )
    assert (invalid.state, invalid.recommended_action) == (None, None)


def test_conclusive_failure_beats_an_inconclusive_requirement():
    decision = decide(S1=INCONCLUSIVE, S2=FAILS, accuracy=MEETS)
    assert decision.state == INADEQUATE
    assert decision.reason == "conclusive failure: S2; not judgeable: S1"


def test_selection_keeps_every_tied_adequate_candidate():
    candidates = [
        SelectionCandidate("c03", ADEQUATE, 600, 3),
        SelectionCandidate("c06", ADEQUATE, 600, 3),
        SelectionCandidate("c05", ADEQUATE, 601, 3),
        SelectionCandidate("cheap", INADEQUATE, 10, 3),
    ]
    assert select_conditionally(candidates) == ("c03", "c06")
    assert select_conditionally(candidates[2:]) == ("c05",)
    assert select_conditionally([SelectionCandidate("x", INADEQUATE, 1, 3)]) == ()


def test_campaign_events_follow_the_s2_ruler_and_absence_rules():
    rule = EventRule(reference=1000.0, relative_precision=0.02)
    d = 20.0

    def record(status="completed", estimate=1000.0, half_width=d):
        interval = None if half_width is None else (estimate - half_width, estimate + half_width)
        return MethodRecord(1, "m", status, 50, estimate, interval, "reason")

    assert score_campaign(record(half_width=d * 1.0199), rule).declared_uncertainty
    assert not score_campaign(record(half_width=d * 1.0201), rule).declared_uncertainty
    assert score_campaign(record(estimate=1000.0 + d), rule).accurate
    assert not score_campaign(record(estimate=1000.0 + d * 1.0001), rule).accurate
    missing = score_campaign(MethodRecord(1, "m", "n_max_reached", 300, None, None, None), rule)
    assert missing == type(missing)(False, False, False, False, None)
    capped = score_campaign(record(status="n_max_reached", half_width=None), rule)
    assert (capped.completed, capped.accurate, capped.contains_reference) == (False, True, None)
    assert rule.half_width_target == pytest.approx(d)
