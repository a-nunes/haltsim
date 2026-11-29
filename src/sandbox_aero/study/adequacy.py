"""A5 state, automatic caveat, recommended action and conditional selection (v1.0 §7.5)."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from sandbox_aero.study.requirement_rules import (
    FAILS,
    INCONCLUSIVE,
    MEETS_WITH_TOLERANCE,
    RequirementOutcome,
)

ADEQUATE = "adequado_sob_condicoes_avaliadas"
INADEQUATE = "inadequado_sob_condicoes_avaliadas"
INSUFFICIENT_EVIDENCE = "evidencia_insuficiente"
INCOMPATIBLE = "incompativel_com_perfil"
# Fixed map from A5 state to recommended action (author decision of 2026-10-19);
# Portuguese protocol text.
RECOMMENDED_ACTION = {
    ADEQUATE: "adotar, sob as condições avaliadas",
    INADEQUATE: "rejeitar, para este perfil",
    INSUFFICIENT_EVIDENCE: "investigar",
    INCOMPATIBLE: "rejeitar, para este perfil",
}
# Fixed caveat text of v1.0 §7.3 for "atende com tolerância".
TOLERANCE_CAVEAT = "exatidão entre 93% e 95%, abaixo do nível nominal"
NO_A5_OUTSIDE_SCOPE = "outside_a5_scope"
NO_A5_TECHNICALLY_INVALID = "technically_invalid"


@dataclass(frozen=True)
class A5Decision:
    """``state`` is None when no A5 is emitted (outside scope or T failure)."""

    state: str | None
    reason: str
    limitations: tuple[str, ...]
    recommended_action: str | None


def decide_a5(
    *,
    eligible: bool,
    compatible: bool,
    technically_valid: bool,
    requirements: Mapping[str, RequirementOutcome],
) -> A5Decision:
    """Decision order of v1.0 §7.5: scope, compatibility, technical validity, sufficiency,
    adequacy requirements.

    A conclusive failure beats an inconclusive requirement, because no further evidence
    could make the method adequate (Step 5 amendment of 2026-10-20).
    """
    if not eligible:
        return A5Decision(None, NO_A5_OUTSIDE_SCOPE, (), None)
    if not compatible:
        return _decision(INCOMPATIBLE, "declared incompatible with the profile (A2)")
    if not technically_valid:
        return A5Decision(None, NO_A5_TECHNICALLY_INVALID, (), None)
    inconclusive = [name for name, outcome in requirements.items() if outcome == INCONCLUSIVE]
    failed = [name for name, outcome in requirements.items() if outcome == FAILS]
    if failed:
        reason = "conclusive failure: " + ", ".join(failed)
        if inconclusive:
            reason += "; not judgeable: " + ", ".join(inconclusive)
        return _decision(INADEQUATE, reason)
    if inconclusive:
        return _decision(INSUFFICIENT_EVIDENCE, "not judgeable: " + ", ".join(inconclusive))
    tolerated = [n for n, outcome in requirements.items() if outcome == MEETS_WITH_TOLERANCE]
    caveats = (TOLERANCE_CAVEAT,) if tolerated else ()
    return _decision(ADEQUATE, "all S requirements met", caveats)


def _decision(state: str, reason: str, limitations: tuple[str, ...] = ()) -> A5Decision:
    return A5Decision(state, reason, limitations, RECOMMENDED_ACTION[state])


@dataclass(frozen=True)
class SelectionCandidate:
    method: str
    a5_state: str | None
    total_cost: int
    campaign_count: int


def select_conditionally(candidates: Sequence[SelectionCandidate]) -> tuple[str, ...]:
    """Adequate candidates with the lowest mean cost; identical means all win (delta = 0).

    Means share one campaign count, so equal means are compared as exact integer totals.
    The tolerance caveat does not break ties.
    """
    counts = {c.campaign_count for c in candidates}
    if len(counts) > 1:
        raise ValueError("candidates must share the same campaign count")
    adequate = [c for c in candidates if c.a5_state == ADEQUATE]
    if not adequate:
        return ()
    lowest = min(c.total_cost for c in adequate)
    return tuple(c.method for c in adequate if c.total_cost == lowest)
