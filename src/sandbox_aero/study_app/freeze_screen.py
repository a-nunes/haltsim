"""Freeze screen: freeze the evidence contract (A3) in a new folder and show the manifests.

The version is the protocol version of the registry (U25), so the screen does not ask
for it. The freeze rules, the refusals and the manifest come from the core. The screen
runs no Git command: it only shows the suggested tag command.
"""

from pathlib import Path
from typing import Any

import streamlit as st

from sandbox_aero.study.protocol_freeze import (
    approval_status,
    freeze,
    frozen_manifests,
    frozen_version,
)
from sandbox_aero.study.protocol_runs import StudyFolders
from sandbox_aero.study_app import gate_panel, help_links, navigation, study_session
from sandbox_aero.study_app.formatting import date_time, study_path
from sandbox_aero.study_app.i18n import known, t
from sandbox_aero.study_app.page_style import confirmation_row, irreversible_block
from sandbox_aero.study_app.substeps import SubStep

KEY = "freeze"
MARKDOWN_SUFFIX = ".md"
SHORT_HASH = 12  # hex digits of a SHA-256 in the table; the full list follows it


def render(step: SubStep, study: study_session.Study) -> None:
    st.caption(help_links.linked_sections(t("freeze.intro")))
    gate_panel.show_gate_states(study)
    folders = StudyFolders(study.folder.absolute())
    frozen = frozen_manifests(folders.frozen_root)
    version = frozen_version(study.registry)
    if version is None:
        st.error(t("freeze.no_version", title=navigation.label_of("contract", "execution")))
    else:
        _freeze_form(study, folders, version, frozen)
    for number, (folder, manifest) in enumerate(reversed(frozen.items())):
        _show_manifest(folder, manifest, study=study.folder, expanded=number == 0)


def select_version(label: str, manifests: dict[Path, dict[str, Any]]) -> Path:
    """Selector of a frozen contract version, the newest first."""
    return st.selectbox(
        label,
        tuple(reversed(manifests)),
        format_func=lambda path: t(
            "freeze.version_option", version=manifests[path]["version"], folder=path.name
        ),
    )


def _freeze_form(
    study: study_session.Study,
    folders: StudyFolders,
    version: str,
    frozen: dict[Path, dict[str, Any]],
) -> None:
    st.subheader(t("freeze.header"))
    contract = navigation.label_of("contract", "execution")
    if version in {manifest["version"] for manifest in frozen.values()}:
        st.success(t("freeze.already", version=version, title=contract))
        st.button(t("freeze.button"), type="primary", disabled=True, key="freeze.button")
        return
    if frozen:
        st.warning(t("freeze.new_version"))
    name = st.text_input(t("freeze.folder"), version)
    st.caption(t("freeze.folder_help"))
    status = approval_status(study.registry, study.approvals)
    gates = "\n".join(
        t(
            "freeze.gate",
            gate=gate,
            name=t(f"gate.{gate}.name"),
            state=gate_panel.approval_label(state),
        )
        for gate, state in status.items()
    )
    with st.expander(t("freeze.what")):
        st.markdown(t("freeze.summary", version=version, gates=gates, folder=name))
    with irreversible_block("freeze"):
        left, right = confirmation_row()
        confirmed = left.checkbox(
            t("freeze.confirm", version=version), key=f"freeze.confirm.{version}"
        )
        left.caption(t("freeze.confirm_help", folder=name))
        clicked = right.button(
            t("freeze.button"), type="primary", disabled=not confirmed, key="freeze.button"
        )
    if not clicked:
        return
    try:
        out_dir = folders.frozen(name)
        freeze(study.registry, study.approvals, out_dir=out_dir, version=version)
    except ValueError as error:
        st.error(t("freeze.refused", error=error))
        return
    study_session.flash(t("freeze.done", version=version, folder=out_dir.name))


def _show_manifest(folder: Path, manifest: dict[str, Any], *, study: Path, expanded: bool) -> None:
    shown = study_path(folder, study)
    with st.expander(
        t("freeze.manifest", version=manifest["version"], folder=shown), expanded=expanded
    ):
        st.markdown(t("freeze.a3_hash", hash=manifest["a3_sha256"]))
        st.markdown(
            t(
                "freeze.revision",
                revision=manifest["code"]["revision"],
                when=date_time(manifest["created_at"]),
            )
        )
        hashes = {**manifest["files"], **manifest.get("repository_files", {})}
        st.table(
            [
                {t("freeze.file"): name, t("freeze.short_hash"): digest[:SHORT_HASH]}
                for name, digest in hashes.items()
            ]
        )
        st.caption(t("freeze.full_hashes"))
        st.code("\n".join(f"{digest}  {name}" for name, digest in hashes.items()), language=None)
        st.caption(t("freeze.tag_help"))
        st.code(manifest["suggested_tag_command"], language="bash")
        st.caption(t("freeze.markdown", folder=shown))
        for name in (name for name in manifest["files"] if name.endswith(MARKDOWN_SUFFIX)):
            st.download_button(
                download_label(name),
                (folder / name).read_text(encoding="utf-8"),
                file_name=name,
                mime="text/markdown",
                icon=":material/download:",
                key=f"download.{folder.name}.{name}",
            )


def download_label(name: str) -> str:
    """Document name and file name of a frozen Markdown file: "Perfil da campanha (A1) — a1.md"."""
    key = f"document.{name.removesuffix(MARKDOWN_SUFFIX)}"
    return t("download.label", document=t(key), file=name) if known(key) else name
