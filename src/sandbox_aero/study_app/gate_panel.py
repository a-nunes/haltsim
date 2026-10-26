"""Check and approval of one Gate on the saved registry (decision D2).

The check and the approval rules are in the core (``protocol_gates``, ``protocol_freeze``).
The panel shows the approval state, lists the pendings with item and v0.3 section, and
records an approval with the approver's name.
"""

import streamlit as st

from sandbox_aero.study.protocol_freeze import (
    ABSENT,
    GATE_CHECKS,
    GATE_SECTIONS,
    VALID,
    approval_status,
    approve,
    save_approvals,
)
from sandbox_aero.study.protocol_schema import Pending
from sandbox_aero.study_app.study_session import Study, flash


def render_gate(study: Study, gate: int, *, unsaved: bool) -> None:
    st.header(f"Gate {gate}")
    section = GATE_SECTIONS[gate].upper()
    _show_approval(study, gate, section)
    if st.button(f"Conferir Gate {gate}"):
        _show_pendings(study, gate)
    approver = st.text_input("Nome de quem aprova", key=f"gate{gate}.approver")
    if unsaved:
        st.warning(
            f"Há mudanças não salvas. A conferência e a aprovação usam o {section} salvo. "
            "Salve antes de aprovar."
        )
    if st.button(f"Aprovar Gate {gate}", disabled=unsaved):
        try:
            approvals = approve(study.registry, study.approvals, gate, approver=approver)
        except ValueError as error:
            st.error(str(error))
            return
        save_approvals(approvals, study.approvals_path)
        flash(f"Gate {gate} aprovado por {approver.strip()}.")


def show_gate_states(study: Study) -> dict[int, str]:
    """Table of Gates 1–3 with the approval state and the pendings; return the states."""
    status = approval_status(study.registry, study.approvals)
    st.table(
        [
            {
                "Gate": f"Gate {gate}",
                "Aprovação": status[gate],
                "Pendências": len(check(study.registry)),
            }
            for gate, check in GATE_CHECKS.items()
        ]
    )
    return status


def _show_approval(study: Study, gate: int, section: str) -> None:
    state = approval_status(study.registry, study.approvals)[gate]
    if state == ABSENT:
        st.info(f"Aprovação do Gate {gate}: {ABSENT}. Nenhuma pessoa aprovou o Gate {gate}.")
        return
    record = study.approvals[str(gate)]
    who = f"{record['approver']} em {record['approved_at']}"
    if state == VALID:
        st.success(f"Aprovação do Gate {gate}: {VALID}. Aprovado por {who}.")
    else:
        st.warning(
            f"Aprovação do Gate {gate}: {state}. O {section} mudou depois da aprovação de "
            f"{who}. Confira e aprove de novo."
        )


def _show_pendings(study: Study, gate: int) -> None:
    show_pendings(GATE_CHECKS[gate](study.registry), f"O Gate {gate}")


def show_pendings(pendings: tuple[Pending, ...], subject: str) -> None:
    """List the pendings of a check with item and v0.3 section; ``subject`` names the check."""
    if not pendings:
        st.success(
            f"{subject} tem 0 pendências. A checagem confere presença e consistência; "
            "a aprovação continua humana."
        )
        return
    st.error(f"{subject} tem {len(pendings)} pendência(s).")
    st.markdown(
        "\n".join(
            f"- **{pending.item}**: {pending.message} (v0.3 {pending.section})"
            for pending in pendings
        )
    )
