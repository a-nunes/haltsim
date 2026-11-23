"""Check and approval of one Gate on the saved registry (decision D2).

The check and the approval rules are in the core (``protocol_gates``, ``protocol_freeze``).
The panel shows the question, the approval state and the pendings of the check, grouped
by the sub-step that clears them, each group with a button that opens it. A pending
reads in plain words; its item code, its v1.0 section (a link to Help) and any technical
detail sit in its (?) help. Before an approval, one confirmation row states what the
approval signs: the saved section and its SHA-256. A valid approval shows as done, with
no approve button.
"""

import streamlit as st

from sandbox_aero.study.protocol_freeze import (
    ABSENT,
    GATE_CHECKS,
    GATE_SECTIONS,
    INVALID,
    VALID,
    approval_status,
    approve,
    gate_section_hash,
    save_approvals,
)
from sandbox_aero.study.protocol_gates import precheck_gate3
from sandbox_aero.study.protocol_schema import Pending
from sandbox_aero.study_app import help_links, navigation
from sandbox_aero.study_app.formatting import date_time
from sandbox_aero.study_app.i18n import t
from sandbox_aero.study_app.page_style import confirmation_row, irreversible_block
from sandbox_aero.study_app.setting_texts import gap_lines, open_step_button
from sandbox_aero.study_app.study_session import Study, flash
from sandbox_aero.study_app.substep_states import Placed, place

SHORT_HASH = 12  # hex digits of the section SHA-256 shown before an approval
# The core states an approval in Portuguese words; the screen shows them in the language.
APPROVAL_LABELS = {VALID: "approval.valid", INVALID: "approval.invalid", ABSENT: "approval.absent"}
# The screen whose fields clear the pendings of each Gate check.
GATE_SCREENS = {1: "profile", 2: "cards", 3: "contract"}
GATE3 = 3


def render_gate(study: Study, gate: int, *, unsaved: bool = False) -> None:
    st.caption(t("gate.question", question=t(f"gate.{gate}.question")))
    state = approval_status(study.registry, study.approvals)[gate]
    _show_approval(study, gate, state)
    show_placed(_placed(study, gate), t("gate.subject", gate=gate))
    if unsaved:
        st.warning(t("gate.unsaved", section=_section(gate)))
    if state == VALID:
        return  # the approval is done; a change in the saved section asks for a new one
    _approve_form(study, gate, unsaved=unsaved)


def gate_title(gate: int) -> str:
    return t("gate.title", gate=gate, name=t(f"gate.{gate}.name"))


def approval_label(state: str) -> str:
    """The approval state of the core, in the session language."""
    return t(APPROVAL_LABELS[state]) if state in APPROVAL_LABELS else state


def _placed(study: Study, gate: int) -> tuple[Placed, ...]:
    """The pendings of the Gate check, each with the sub-step that clears it.

    A Gate 3 pending outside the pre-check is a missing reference r: the reference
    sub-step clears it.
    """
    pendings = GATE_CHECKS[gate](study.registry)
    if gate != GATE3:
        return place(pendings, GATE_SCREENS[gate])
    precheck = precheck_gate3(study.registry)
    reference = navigation.holding("reference", "reference_r")
    missing_r = tuple(Placed(p, reference) for p in pendings if p not in precheck)
    return (*place(precheck, GATE_SCREENS[gate]), *missing_r)


def _approve_form(study: Study, gate: int, *, unsaved: bool) -> None:
    """One confirmation row: the statement, the approver's name and the approve button.

    The fields and the button form one ``st.form``, so a single click sends the typed name.
    """
    digest = gate_section_hash(study.registry, gate)[:SHORT_HASH]
    with irreversible_block(f"gate{gate}"), st.form(f"gate{gate}.approval", border=False):
        left, right = confirmation_row()
        with left:
            confirmed = st.checkbox(
                t("gate.confirm", gate=gate, name=t(f"gate.{gate}.name")),
                key=f"gate{gate}.confirm",
            )
            st.caption(t("gate.confirm_help", section=_section(gate), hash=digest))
            approver = st.text_input(
                t("gate.approver"), key=f"gate{gate}.approver", help=t("gate.approver_help")
            )
        with right:
            sent = st.form_submit_button(
                t("gate.approve", gate=gate), type="primary", disabled=unsaved
            )
    if not sent:
        return
    if not confirmed:
        st.error(t("gate.confirm_missing", gate=gate))
        return
    if not approver.strip():
        st.error(t("gate.approver_missing", gate=gate))
        return
    try:
        approvals = approve(study.registry, study.approvals, gate, approver=approver)
    except ValueError as error:
        status = approval_status(study.registry, study.approvals)
        pendings = GATE_CHECKS[gate](study.registry)
        if any(status[earlier] != VALID for earlier in range(1, gate)) or not pendings:
            st.error(str(error))  # the core names the earlier Gate to approve, in words
        else:
            # A refusal for pendings would repeat the list above; it says what to do.
            st.error(t("gate.refused_pendings", gate=gate, count=len(pendings)))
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
                t("gate.column"): gate_title(gate),
                t("gate.column.approval"): approval_label(status[gate]),
                t("gate.column.pendings"): len(check(study.registry)),
            }
            for gate, check in GATE_CHECKS.items()
        ]
    )
    return status


def _show_approval(study: Study, gate: int, state: str) -> None:
    if state == ABSENT:
        st.info(t("gate.absent", gate=gate, state=approval_label(ABSENT)))
        return
    record = study.approvals[str(gate)]
    values = {
        "gate": gate,
        "state": approval_label(state),
        "approver": record["approver"],
        "when": date_time(record["approved_at"]),
        "section": _section(gate),
        "hash": record["section_hash"][:SHORT_HASH],
    }
    if state == VALID:
        st.success(t("gate.valid", **values))
    else:
        st.warning(t("gate.invalid", **values))


def show_placed(placed: tuple[Placed, ...], subject: str) -> None:
    """The pendings of a check, grouped by the sub-step that clears them.

    Each group names its sub-step and has a button that opens it; a pending that no
    sub-step shows goes last, under "Outras pendências".
    """
    if not placed:
        st.success(t("pendings.none", subject=subject))
        return
    st.error(t("pendings.some", subject=subject, count=len(placed)))
    owners = list(dict.fromkeys(p.substep for p in placed))
    for owner in sorted(owners, key=lambda key: (key is None, _order(key))):
        group = [p.pending for p in placed if p.substep == owner]
        with st.container(border=True, key=f"hs-pendings-{owner or 'other'}".replace(".", "-")):
            title = t("pendings.other") if owner is None else navigation.label(owner)
            st.markdown(f"**{title}**")
            _bullets(group)
            if owner is not None:
                open_step_button(owner, key=f"pendings.open.{owner}")


def _order(key: str | None) -> int:
    keys = navigation.order()
    return keys.index(key) if key in keys else len(keys)


def pending_text(pending: Pending) -> str:
    """A pending in plain words: the named gaps of the configuration, or the message."""
    return " ".join(gap_lines(pending.gaps)) if pending.gaps else pending.message


def pending_help(pending: Pending) -> str:
    """The (?) help of a pending: item code, v1.0 section as a Help link, technical detail."""
    where = t(
        "pendings.where",
        item=pending.item,
        section=help_links.linked_sections(pending.section),
    )
    if pending.detail:
        return f"{where}\n\n{t('pendings.detail', detail=pending.detail)}"
    return where


def _bullets(pendings: list[Pending]) -> None:
    for pending in pendings:
        st.markdown(f"- {pending_text(pending)}", help=pending_help(pending))


def show_pendings(pendings: tuple[Pending, ...], subject: str) -> None:
    """List the pendings of a check with item and v1.0 section; ``subject`` names the check."""
    if not pendings:
        st.success(t("pendings.none", subject=subject))
        return
    st.error(t("pendings.some", subject=subject, count=len(pendings)))
    _bullets(list(pendings))
