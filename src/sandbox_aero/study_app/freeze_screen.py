"""T5 freeze screen: freeze the A3 in a new folder and show the manifests.

The version is the protocol version of the registry (U25), so the screen does not ask
for it. The freeze rules, the refusals and the manifest come from the core. The screen
runs no Git command: it only shows the suggested tag command.
"""

from pathlib import Path
from typing import Any

import streamlit as st

from sandbox_aero.study.protocol_freeze import freeze, frozen_manifests, frozen_version
from sandbox_aero.study.protocol_runs import StudyFolders
from sandbox_aero.study_app import contract_screen, gate_panel, navigation, study_session

KEY = "freeze"
MARKDOWN_SUFFIX = ".md"


def render() -> None:
    st.title(navigation.title(KEY))
    study_session.show_flash()
    study = study_session.open_study()
    if study is None:
        return
    st.write(
        "Congele o A3 numa pasta nova (v1.0 §11). O congelamento exige os Gates 1–3 "
        "aprovados e válidos e a árvore Git limpa (U22). A versão é a versão do protocolo "
        "(U25), da configuração de execução."
    )
    gate_panel.show_gate_states(study)
    folders = StudyFolders(study.folder.absolute())
    frozen = frozen_manifests(folders.frozen_root)
    version = frozen_version(study.registry)
    if version is None:
        st.error(
            "Falta a versão do protocolo (protocol_version, U25). Preencha a versão na tela "
            f"{navigation.title(contract_screen.KEY)}."
        )
    else:
        _freeze_form(study, folders, version, frozen)
    for number, (folder, manifest) in enumerate(reversed(frozen.items())):
        _show_manifest(folder, manifest, expanded=number == 0)


def select_version(label: str, manifests: dict[Path, dict[str, Any]]) -> Path:
    """Selector of a frozen A3 version, the newest first."""
    return st.selectbox(
        label,
        tuple(reversed(manifests)),
        format_func=lambda path: f"Versão {manifests[path]['version']} ({path.name})",
    )


def _freeze_form(
    study: study_session.Study,
    folders: StudyFolders,
    version: str,
    frozen: dict[Path, dict[str, Any]],
) -> None:
    st.header("Congelar")
    st.write(f"Versão do A3 (U25): **{version}**")
    if version in {manifest["version"] for manifest in frozen.values()}:
        st.info(
            f"A versão {version} já está congelada. Uma versão nova muda o U25 na tela "
            f"{navigation.title(contract_screen.KEY)}."
        )
    elif frozen:
        st.warning(
            "Este estudo já tem uma versão congelada. Uma versão nova exige uma entrada nova "
            "no U27 (data, mudança, motivo e decisão) e uma nova aprovação do Gate 3."
        )
    name = st.text_input("Pasta nova, dentro de congelado/", version)
    st.caption(f"A pasta congelado/ fica em {folders.frozen_root}.")
    if not st.button("Congelar", type="primary"):
        return
    try:
        out_dir = folders.frozen(name)
        freeze(study.registry, study.approvals, out_dir=out_dir, version=version)
    except ValueError as error:
        st.error(f"O A3 não foi congelado. {error}")
        return
    study_session.flash(f"A3 {version} congelado em {out_dir}.")


def _show_manifest(folder: Path, manifest: dict[str, Any], *, expanded: bool) -> None:
    with st.expander(f"Versão {manifest['version']}: {folder}", expanded=expanded):
        st.markdown(f"Hash do A3 (SHA-256): `{manifest['a3_sha256']}`")
        st.markdown(
            f"Revisão do código: `{manifest['code']['revision']}`. "
            f"Congelado em {manifest['created_at']}."
        )
        hashes = {**manifest["files"], **manifest.get("repository_files", {})}
        st.table([{"Arquivo": name, "SHA-256": digest} for name, digest in hashes.items()])
        st.caption(
            "Comando de tag sugerido. O HaltSim não roda comandos Git. Rode o comando no "
            "terminal, se quiser a tag."
        )
        st.code(manifest["suggested_tag_command"], language="bash")
        st.caption(f"A1, A2 e A3 em Markdown, na pasta {folder}:")
        for name in (name for name in manifest["files"] if name.endswith(MARKDOWN_SUFFIX)):
            st.download_button(
                name,
                (folder / name).read_text(encoding="utf-8"),
                file_name=name,
                mime="text/markdown",
                key=f"download.{folder.name}.{name}",
            )
