"""Human approval of Gates 1–3 and freeze of the A3 (decision D2; v1.0 §8 and §11).

An approval records the Gate, the approver, the date and the SHA-256 of the Gate section
(Gate 1 = ``a1``, Gate 2 = ``a2``, Gate 3 = ``a3``); it is invalid once that section
changes. The freeze writes, in a new folder, the ``study-*`` configuration, A1–A3 in
Markdown and a manifest with hashes and provenance. The version is the protocol version
of the registry (U25). The frozen folders of a study are siblings (``congelado/<versao>/``).
Nothing here runs a Git command that changes the repository: the tag command is only
suggested.
"""

import json
import shlex
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from sandbox_aero.study.protocol_gates import check_gate1, check_gate2, check_gate3
from sandbox_aero.study.protocol_registry import (
    JUSTIFICATIONS,
    SECTIONS,
    a3_hash,
    card_label,
    export_a3_config,
    section_hash,
)
from sandbox_aero.study.protocol_schema import (
    A1_FIELDS,
    CARD_FIELDS,
    PROTOCOL_FIELDS,
    U_ITEMS,
    FieldSpec,
    ItemSource,
    Source,
)
from sandbox_aero.study.run_outputs import (
    REPOSITORY,
    artifact_hashes,
    code_provenance,
    replace_json,
    utc_now,
    write_new_json,
    write_new_text,
)

APPROVALS_FILE = "aprovacoes.json"
FROZEN_CONFIG = "a3-config.json"
MANIFEST = "manifest.json"
VALID, INVALID, ABSENT = "válida", "inválida", "ausente"
GATE_SECTIONS = dict(zip((1, 2, 3), SECTIONS, strict=True))
GATE_CHECKS = {1: check_gate1, 2: check_gate2, 3: check_gate3}
APPROVAL_FIELDS = frozenset({"gate", "approver", "approved_at", "section_hash"})
NOT_FILLED = "não preenchido"
# Repository files that a frozen run depends on (U21): the lockfile and the methodology in
# force. The freezes before 2026-11-09 recorded the v0.3 instead, which is now only in the
# repository history (docs/metodologia-experimental-v0.3.md). The freezes before 2026-11-29
# recorded the hash of the earlier v1.0 text, which is also in the repository history.
REPOSITORY_FILES = ("uv.lock", "docs/metodologia-experimental-v1.0.md")
_PROTOCOL = {spec.key: spec for spec in PROTOCOL_FIELDS}


def approve(
    registry: Mapping[str, Any], approvals: Mapping[str, Any], gate: int, *, approver: str
) -> dict[str, Any]:
    """New approvals with ``gate`` approved; the earlier Gates must be valid, no pending."""
    if gate not in GATE_SECTIONS:
        raise ValueError(f"Gate desconhecido: {gate}. Use 1, 2 ou 3.")
    if not approver.strip():
        raise ValueError("Informe o nome de quem aprova.")
    status = approval_status(registry, approvals)
    for earlier in range(1, gate):
        if status[earlier] != VALID:
            raise ValueError(
                f"Aprove antes o Gate {earlier}: a aprovação dele está {status[earlier]}."
            )
    _refuse_pendings(registry, gate)
    record = {
        "gate": gate,
        "approver": approver.strip(),
        "approved_at": utc_now(),
        "section_hash": gate_section_hash(registry, gate),
    }
    return {**approvals, str(gate): record}


def gate_section_hash(registry: Mapping[str, Any], gate: int) -> str:
    """SHA-256 of the section that an approval of ``gate`` signs, as ``approve`` records it."""
    return section_hash(registry, GATE_SECTIONS[gate])


def approval_status(registry: Mapping[str, Any], approvals: Mapping[str, Any]) -> dict[int, str]:
    """State of each Gate approval: valid, invalid (its section changed) or absent."""
    status = {}
    for gate in GATE_SECTIONS:
        record = approvals.get(str(gate))
        if record is None:
            status[gate] = ABSENT
        else:
            same = record["section_hash"] == gate_section_hash(registry, gate)
            status[gate] = VALID if same else INVALID
    return status


def load_approvals(path: Path) -> dict[str, Any]:
    """Read ``aprovacoes.json``; a missing file means no Gate is approved yet."""
    if not path.exists():
        return {}
    approvals = json.loads(path.read_text(encoding="utf-8"))
    _check_approvals(approvals)
    return approvals


def save_approvals(approvals: Mapping[str, Any], path: Path) -> Path:
    """Atomic write; refuses approvals that ``load_approvals`` would refuse."""
    _check_approvals(approvals)
    return replace_json(path, approvals)


def artifact_markdown(registry: Mapping[str, Any]) -> dict[str, str]:
    """A1, A2 and A3 in Markdown, from the schema: label, value and origin of each field."""
    a1 = [line for spec in A1_FIELDS for line in _field(spec, registry["a1"], "##")]
    a2 = []
    for number, card in enumerate(registry["a2"]["metodos"], start=1):
        a2 += [f"## Ficha {number}: {card_label(card, number)}", ""]
        a2 += [line for spec in CARD_FIELDS for line in _field(spec, card, "###")]
    a3 = []
    for item in U_ITEMS:
        a3 += [f"## {item.id} {item.label}", "", f"- Seção: v1.0 {item.section}"]
        a3 += [line for source in item.sources for line in _source(source, registry)]
        a3.append("")
    return {
        "a1.md": _document("A1: perfil da campanha", a1),
        "a2.md": _document("A2: fichas dos métodos", a2),
        "a3.md": _document("A3: contrato de evidência (U01–U28)", a3),
    }


def freeze_manifest(
    registry: Mapping[str, Any],
    approvals: Mapping[str, Any],
    *,
    version: str,
    created_at: str,
    provenance: Mapping[str, Any],
    file_hashes: Mapping[str, str],
    repository_hashes: Mapping[str, str],
) -> dict[str, Any]:
    """Manifest of a frozen A3 (U21–U23, U25); the U27 entries let a next version check."""
    digest = a3_hash(registry)
    return {
        "version": version,
        "created_at": created_at,
        "a3_sha256": digest,
        "approvals": {str(gate): approvals[str(gate)] for gate in GATE_SECTIONS},
        "amendments": registry["a3"]["protocolo"].get("amendments") or [],
        "code": dict(provenance),
        "files": dict(file_hashes),
        "repository_files": dict(repository_hashes),
        "suggested_tag_command": suggested_tag_command(version, provenance["revision"], digest),
    }


def suggested_tag_command(version: str, revision: str, a3_sha256: str) -> str:
    """Git tag command for a person to run; the freeze never runs it."""
    message = f"A3 {version} congelado; SHA-256 do A3: {a3_sha256}"
    return f"git tag -a {shlex.quote('a3-' + version)} {revision} -m {shlex.quote(message)}"


def freeze(
    registry: Mapping[str, Any], approvals: Mapping[str, Any], *, out_dir: Path, version: str
) -> dict[str, Any]:
    """Freeze the A3 in ``out_dir`` (new) and return the manifest; nothing is overwritten.

    Refuses: a version other than the protocol version of the registry (U25); a Gate
    without a valid approval or with a pending; an existing folder; a version used by a
    sibling frozen folder; a new version without a new U27 entry; a dirty or unreadable
    Git tree (U22).
    """
    expected = frozen_version(registry)
    if expected is None:
        raise ValueError(
            "Preencha a versão congelada do contrato (a3.execucao.protocol_version, U25)."
        )
    if version != expected:
        raise ValueError(
            f"A versão {version} difere da versão congelada do contrato (U25): {expected}. "
            "O congelamento usa a versão do registro."
        )
    status = approval_status(registry, approvals)
    missing = [f"Gate {gate} ({state})" for gate, state in status.items() if state != VALID]
    if missing:
        raise ValueError(
            f"Congelar exige os Gates 1–3 aprovados e válidos. Falta: {', '.join(missing)}."
        )
    for gate in GATE_CHECKS:  # an approval covers its own section only
        _refuse_pendings(registry, gate)
    if out_dir.exists():
        raise ValueError(f"A pasta {out_dir} já existe. Escolha uma pasta nova.")
    previous = list(frozen_manifests(out_dir.parent).values())
    if any(manifest["version"] == version for manifest in previous):
        raise ValueError(f"A versão {version} já foi congelada neste estudo. Use uma versão nova.")
    if previous and not _has_new_amendment(registry, previous):
        raise ValueError(
            "Uma versão nova depois do congelamento exige uma entrada nova no U27 (data, "
            "mudança, motivo e decisão). Registre a emenda e aprove de novo o Gate 3."
        )
    provenance = code_provenance()
    _refuse_unclean_tree(provenance)
    repository_hashes = artifact_hashes(REPOSITORY, REPOSITORY_FILES)
    markdown = artifact_markdown(registry)
    out_dir.mkdir(parents=True)
    write_new_json(out_dir / FROZEN_CONFIG, export_a3_config(registry))
    for name, text in markdown.items():
        write_new_text(out_dir / name, text)
    manifest = freeze_manifest(
        registry,
        approvals,
        version=version,
        created_at=utc_now(),
        provenance=provenance,
        file_hashes=artifact_hashes(out_dir, [FROZEN_CONFIG, *markdown]),
        repository_hashes=repository_hashes,
    )
    write_new_json(out_dir / MANIFEST, manifest)
    return manifest


def frozen_version(registry: Mapping[str, Any]) -> str | None:
    """Version of a freeze: the protocol version of the execution configuration (U25)."""
    execution = (registry.get("a3") or {}).get("execucao") or {}
    version = execution.get("protocol_version")
    return version if isinstance(version, str) and version.strip() else None


def frozen_manifests(frozen_dir: Path) -> dict[Path, dict[str, Any]]:
    """Manifests of the frozen folders in ``frozen_dir``, by folder, in name order."""
    manifests = {
        path.parent: json.loads(path.read_text(encoding="utf-8"))
        for path in sorted(frozen_dir.glob(f"*/{MANIFEST}"))
    }
    return {folder: manifest for folder, manifest in manifests.items() if "a3_sha256" in manifest}


def _refuse_pendings(registry: Mapping[str, Any], gate: int) -> None:
    pendings = GATE_CHECKS[gate](registry)
    if pendings:
        first = pendings[0]
        raise ValueError(
            f"O Gate {gate} tem {len(pendings)} pendência(s). A primeira: {first.message}"
        )


def _check_approvals(approvals: Any) -> None:
    if not isinstance(approvals, dict):
        raise ValueError(f"{APPROVALS_FILE}: expected an object")
    for key, record in approvals.items():
        if key not in {str(gate) for gate in GATE_SECTIONS}:
            raise ValueError(f"{APPROVALS_FILE}: unknown key {key}")
        if not isinstance(record, dict) or set(record) != APPROVAL_FIELDS:
            raise ValueError(
                f"{APPROVALS_FILE}: {key} must have the keys {sorted(APPROVAL_FIELDS)}"
            )
        if record["gate"] != int(key):
            raise ValueError(f"{APPROVALS_FILE}: {key} records gate {record['gate']}")


def _has_new_amendment(registry: Mapping[str, Any], previous: list[dict[str, Any]]) -> bool:
    frozen = [entry for manifest in previous for entry in manifest.get("amendments") or []]
    current = registry["a3"]["protocolo"].get("amendments") or []
    return any(entry not in frozen for entry in current)


def _refuse_unclean_tree(provenance: Mapping[str, Any]) -> None:
    porcelain = provenance["status_porcelain"]
    if provenance["revision"] is None or porcelain is None:
        raise ValueError("Não foi possível ler a revisão e o estado da árvore Git (U22).")
    if porcelain:
        # code_provenance strips the porcelain text, so the first status may lose its space.
        files = ", ".join(line.split(maxsplit=1)[1] for line in porcelain.splitlines())
        raise ValueError(
            f"A árvore Git está suja (U22). Faça commit ou remova as mudanças de: {files}."
        )


def _document(title: str, lines: list[str]) -> str:
    return "\n".join([f"# {title}", "", *lines]).rstrip() + "\n"


def _field(spec: FieldSpec, values: Mapping[str, Any], heading: str) -> list[str]:
    lines = [f"{heading} {spec.id} {spec.label}", ""]
    lines.append(f"- Origem: {spec.item_class.value} (v1.0 {spec.section})")
    lines += _value("Valor", values.get(spec.key))
    if spec.requires_justification:
        lines += _value("Justificativa", (values.get(JUSTIFICATIONS) or {}).get(spec.key))
    return [*lines, ""]


def _source(source: ItemSource, registry: Mapping[str, Any]) -> list[str]:
    lines = [f"- Origem: {source.kind.value} ({', '.join(source.where)})"]
    if source.kind is Source.EXECUTION:
        execution = registry["a3"]["execucao"]
        lines += _value("Valor", {path: _resolve(execution, path) for path in source.where})
    elif source.kind is Source.CARD:
        cards = registry["a2"]["metodos"]
        lines += _value(
            "Valor",
            {
                card_label(card, number): {key: card.get(key) for key in source.where}
                for number, card in enumerate(cards, start=1)
            },
        )
    elif source.kind is Source.PROTOCOL:
        protocol = registry["a3"]["protocolo"]
        for key in source.where:
            spec = _PROTOCOL[key]
            lines += _value(f"{spec.id} {spec.label}", protocol.get(key))
            if spec.requires_justification:
                lines += _value("Justificativa", (protocol.get(JUSTIFICATIONS) or {}).get(key))
    return lines


def _resolve(value: Any, path: str) -> Any:
    """Value at a dotted configuration path; ``name[]`` maps a list by item name."""
    head, _, rest = path.partition(".")
    if head.endswith("[]"):
        items = value.get(head[:-2]) or []
        return {
            item.get("name", str(index)): _resolve(item, rest) if rest else item
            for index, item in enumerate(items)
        }
    child = value.get(head)
    return _resolve(child, rest) if rest and isinstance(child, dict) else child


def _value(label: str, value: Any) -> list[str]:
    if isinstance(value, dict | list):
        return [
            f"- {label}:",
            "",
            "```json",
            json.dumps(value, indent=2, ensure_ascii=False),
            "```",
            "",
        ]
    shown = NOT_FILLED if value is None else value if isinstance(value, str) else json.dumps(value)
    return [f"- {label}: {shown}"]
