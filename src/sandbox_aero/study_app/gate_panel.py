"""Check and approval of one Gate on the saved registry (decision D2).

The check and the approval rules are in the core (``protocol_gates``, ``protocol_freeze``).
The panel shows the approval state and lists the pendings with item and v1.0 section.
Before an approval, it states what the approval signs: the Gate, its question, the saved
section and its SHA-256. A valid approval shows as done, with no approve button.
"""

import streamlit as st

from sandbox_aero.study.protocol_freeze import (
    ABSENT,
    GATE_CHECKS,
    GATE_SECTIONS,
    VALID,
    approval_status,
    approve,
    gate_section_hash,
    save_approvals,
)
from sandbox_aero.study.protocol_schema import Pending
from sandbox_aero.study_app.i18n import t
from sandbox_aero.study_app.study_session import Study, flash

SHORT_HASH = 12  # hex digits of the section SHA-256 shown before an approval


def render_gate(study: Study, gate: int, *, unsaved: bool) -> None:
    st.header(t("gate.title", gate=gate, name=t(f"gate.{gate}.name")))
    st.caption(t("gate.question", question=t(f"gate.{gate}.question")))
    state = approval_status(study.registry, study.approvals)[gate]
    _show_approval(study, gate, state)
    if st.button(f"Conferir Gate {gate}"):
        _show_pendings(study, gate)
    if unsaved:
        st.warning(t("gate.unsaved", section=_section(gate)))
    if state == VALID:
        return  # the approval is done; a change in the saved section asks for a new one
    _approve_form(study, gate, unsaved=unsaved)


def _approve_form(study: Study, gate: int, *, unsaved: bool) -> None:
    """What the approval signs, the approver's name and the approve button."""
    digest = gate_section_hash(study.registry, gate)[:SHORT_HASH]
    st.markdown(
        t(
            "gate.summary",
            gate=gate,
            name=t(f"gate.{gate}.name"),
            question=t(f"gate.{gate}.question"),
            section=_section(gate),
            hash=digest,
        )
    )
    approver = st.text_input(t("gate.approver"), key=f"gate{gate}.approver")
    st.caption(t("gate.approver_help"))
    disabled = unsaved or not approver.strip()
    if not st.button(t("gate.approve", gate=gate), disabled=disabled):
        return
    try:
        approvals = approve(study.registry, study.approvals, gate, approver=approver)
    except ValueError as error:
        st.error(str(error))
        return
    save_approvals(approvals, study.approvals_path)
    flash(t("gate.approved", gate=gate, approver=approver.strip(), hash=digest))


def _section(gate: int) -> str:
    return t(f"section.{GATE_SECTIONS[gate]}")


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


def _show_approval(study: Study, gate: int, state: str) -> None:
    if state == ABSENT:
        st.info(t("gate.absent", gate=gate, state=ABSENT))
        return
    record = study.approvals[str(gate)]
    values = {
        "gate": gate,
        "state": state,
        "approver": record["approver"],
        "when": record["approved_at"],
        "section": _section(gate),
        "hash": record["section_hash"][:SHORT_HASH],
    }
    if state == VALID:
        st.success(t("gate.valid", **values))
    else:
        st.warning(t("gate.invalid", **values))


def _show_pendings(study: Study, gate: int) -> None:
    show_pendings(GATE_CHECKS[gate](study.registry), f"O Gate {gate}")


def show_pendings(pendings: tuple[Pending, ...], subject: str) -> None:
    """List the pendings of a check with item and v1.0 section; ``subject`` names the check."""
    if not pendings:
        st.success(
            f"{subject} tem 0 pendências. A checagem confere presença e consistência; "
            "a aprovação continua humana."
        )
        return
    st.error(f"{subject} tem {len(pendings)} pendência(s).")
    st.markdown(
        "\n".join(
            f"- **{pending.item}**: {pending.message} (v1.0 {pending.section})"
            for pending in pendings
        )
    )
