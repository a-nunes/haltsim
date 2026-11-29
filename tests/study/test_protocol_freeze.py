import json
from datetime import datetime
from pathlib import Path

import pytest

from sandbox_aero.study import protocol_freeze
from sandbox_aero.study.protocol_freeze import (
    ABSENT,
    INVALID,
    VALID,
    approval_status,
    approve,
    artifact_markdown,
    freeze,
    gate_section_hash,
    load_approvals,
    save_approvals,
)
from sandbox_aero.study.protocol_gates import check_gate1
from sandbox_aero.study.protocol_registry import a3_hash, load_registry, section_hash
from sandbox_aero.study.protocol_schema import A1_FIELDS, CARD_FIELDS, PROTOCOL_FIELDS, U_ITEMS
from sandbox_aero.study.run_outputs import sha256_file

ROOT = Path(__file__).parents[2]
SCENARIO_01 = ROOT / "examples" / "estudo-cenario-01.json"
FROZEN_CONFIG = ROOT / "methodology" / "fuel-route" / "a3-campanha-principal-config.json"
FROZEN_FILES = {"a3-config.json", "a1.md", "a2.md", "a3.md", "manifest.json"}
VERSION = "cenario01-principal-v1"  # a3.execucao.protocol_version of the example (U25)
AMENDMENT = {
    "date": "2026-10-26",
    "change": "Nova versão para o teste.",
    "reason": "Testar a regra do U27.",
    "decision": "Teste.",
}


def c02_reason_stem(config):
    """Remove the C02 exclusion reason and return its text before the parenthesis.

    The frozen contract ends that reason by citing an internal working document; the example
    ends it with the date of the author decision. The text before the parenthesis must agree.
    """
    (c02,) = config["excluded_methods"]
    return c02.pop("reason").partition(" (")[0]


def provenance(porcelain=""):
    return {
        "revision": "0123abc",
        "status_porcelain": porcelain,
        "source_sha256": {},
        "python": "3.12",
        "numpy": "2",
    }


@pytest.fixture
def clean_tree(monkeypatch):
    monkeypatch.setattr(protocol_freeze, "code_provenance", provenance)


@pytest.fixture
def registry():
    return load_registry(SCENARIO_01)


def approve_all(registry, approvals=None):
    approvals = approvals or {}
    for gate in (1, 2, 3):
        approvals = approve(registry, approvals, gate, approver="Teste")
    return approvals


def test_approving_gate_1_records_the_approver_the_date_and_the_a1_hash(registry):
    approvals = approve(registry, {}, 1, approver="Teste")

    record = approvals["1"]
    assert record["approver"] == "Teste" and record["gate"] == 1
    assert datetime.fromisoformat(record["approved_at"]).tzinfo is not None
    assert record["section_hash"] == section_hash(registry, "a1")
    assert record["section_hash"] == gate_section_hash(registry, 1)
    assert approval_status(registry, approvals) == {1: VALID, 2: ABSENT, 3: ABSENT}


def test_changing_an_a1_field_invalidates_the_gate_1_approval(registry):
    approvals = approve(registry, {}, 1, approver="Teste")
    registry["a1"]["estimand"] += " Texto novo."

    assert approval_status(registry, approvals)[1] == INVALID


def test_gate_2_without_a_valid_gate_1_is_refused(registry):
    with pytest.raises(ValueError, match="Aprove antes o Gate 1"):
        approve(registry, {}, 2, approver="Teste")

    approvals = approve(registry, {}, 1, approver="Teste")
    registry["a1"]["estimand"] += " Texto novo."
    with pytest.raises(ValueError, match="Gate 1: a aprovação dele está inválida"):
        approve(registry, approvals, 2, approver="Teste")


def test_a_gate_with_a_pending_is_refused_with_the_first_pending(registry):
    registry["a1"]["estimand"] = None
    first = check_gate1(registry)[0]

    with pytest.raises(ValueError, match="pendência") as refusal:
        approve(registry, {}, 1, approver="Teste")
    assert first.message in str(refusal.value) and first.item not in str(refusal.value)


def test_an_approval_needs_a_name(registry):
    with pytest.raises(ValueError, match="nome"):
        approve(registry, {}, 1, approver="  ")


def test_approvals_round_trip_and_an_unknown_key_is_refused(tmp_path, registry):
    path = tmp_path / "aprovacoes.json"
    assert load_approvals(path) == {}
    approvals = approve_all(registry)

    save_approvals(approvals, path)
    assert load_approvals(path) == approvals

    path.write_text(json.dumps({"4": approvals["1"]}), encoding="utf-8")
    with pytest.raises(ValueError, match="unknown key 4"):
        load_approvals(path)
    with pytest.raises(ValueError, match="must have the keys"):
        save_approvals({"1": {**approvals["1"], "extra": 1}}, path)


def test_markdown_comes_from_the_schema_without_disk(registry):
    markdown = artifact_markdown(registry)

    assert set(markdown) == {"a1.md", "a2.md", "a3.md"}
    assert all(f"## {spec.id} {spec.label}" in markdown["a1.md"] for spec in A1_FIELDS)
    assert markdown["a2.md"].count("## Ficha ") == len(registry["a2"]["metodos"])
    assert all(f"### {spec.id} {spec.label}" in markdown["a2.md"] for spec in CARD_FIELDS)
    assert all(f"## {item.id} {item.label}" in markdown["a3.md"] for item in U_ITEMS)
    assert all(f"{spec.id} {spec.label}:" in markdown["a3.md"] for spec in PROTOCOL_FIELDS)
    assert registry["a1"]["estimand"] in markdown["a1.md"]


def test_scenario_01_freeze_writes_the_frozen_config_markdown_and_manifest(
    tmp_path, registry, clean_tree
):
    out_dir = tmp_path / "congelado" / "v1"
    approvals = approve_all(registry)

    manifest = freeze(registry, approvals, out_dir=out_dir, version=VERSION)

    assert {path.name for path in out_dir.iterdir()} == FROZEN_FILES
    frozen = json.loads(FROZEN_CONFIG.read_text(encoding="utf-8"))
    del frozen["status"]
    written = json.loads((out_dir / "a3-config.json").read_text(encoding="utf-8"))
    assert c02_reason_stem(written) == c02_reason_stem(frozen)
    assert written == frozen
    assert json.loads((out_dir / "manifest.json").read_text(encoding="utf-8")) == manifest
    assert manifest["files"] == {
        name: sha256_file(out_dir / name) for name in FROZEN_FILES - {"manifest.json"}
    }
    assert manifest["version"] == VERSION and manifest["a3_sha256"] == a3_hash(registry)
    assert manifest["approvals"] == approvals and manifest["code"] == provenance()
    repository_files = ("uv.lock", "docs/metodologia-experimental-v1.0.md")
    assert manifest["repository_files"] == {
        name: sha256_file(ROOT / name) for name in repository_files
    }
    assert manifest["suggested_tag_command"].startswith(f"git tag -a a3-{VERSION} 0123abc")


def test_the_freeze_version_is_the_protocol_version_of_the_registry(tmp_path, registry, clean_tree):
    approvals = approve_all(registry)

    with pytest.raises(
        ValueError, match=f"difere da versão congelada do contrato \\(U25\\): {VERSION}"
    ):
        freeze(registry, approvals, out_dir=tmp_path / "v1", version="v1")
    registry["a3"]["execucao"]["protocol_version"] = " "
    with pytest.raises(ValueError, match="Preencha a versão congelada do contrato"):
        freeze(registry, approvals, out_dir=tmp_path / "v1", version=" ")
    assert not (tmp_path / "v1").exists()


def test_two_freezes_of_the_same_registry_give_the_same_a3_hash(tmp_path, registry, clean_tree):
    approvals = approve_all(registry)

    first = freeze(registry, approvals, out_dir=tmp_path / "a" / "v1", version=VERSION)
    second = freeze(registry, approvals, out_dir=tmp_path / "b" / "v1", version=VERSION)

    assert first["a3_sha256"] == second["a3_sha256"]


def test_freeze_refuses_an_existing_folder(tmp_path, registry, clean_tree):
    out_dir = tmp_path / "v1"
    out_dir.mkdir()

    with pytest.raises(ValueError, match="já existe"):
        freeze(registry, approve_all(registry), out_dir=out_dir, version=VERSION)
    assert list(out_dir.iterdir()) == []


def test_freeze_refuses_a_dirty_tree_and_lists_the_files(tmp_path, registry, monkeypatch):
    # Stripped, as code_provenance gives it: the first status lost its leading space.
    porcelain = "M src/sandbox_aero/cli.py\n M README.md\n?? notas.txt"
    monkeypatch.setattr(protocol_freeze, "code_provenance", lambda: provenance(porcelain))

    with pytest.raises(ValueError, match="U22") as refusal:
        freeze(registry, approve_all(registry), out_dir=tmp_path / "v1", version=VERSION)
    assert "src/sandbox_aero/cli.py, README.md, notas.txt" in str(refusal.value)
    assert not (tmp_path / "v1").exists()


def test_freeze_refuses_a_gate_without_a_valid_approval(tmp_path, registry, clean_tree):
    approvals = approve_all(registry)
    registry["a3"]["protocolo"]["outliers"] = "Outra regra."

    with pytest.raises(ValueError, match=r"Gate 3 \(inválida\)"):
        freeze(registry, approvals, out_dir=tmp_path / "v1", version=VERSION)


def test_a_new_version_needs_a_new_u27_entry_and_a_new_version_name(tmp_path, registry, clean_tree):
    frozen_dir = tmp_path / "congelado"
    approvals = approve_all(registry)
    freeze(registry, approvals, out_dir=frozen_dir / "v1", version=VERSION)

    execution = registry["a3"]["execucao"]
    execution["protocol_version"] = "v2"
    approvals = approve(registry, approvals, 3, approver="Teste")
    with pytest.raises(ValueError, match="entrada nova no U27"):
        freeze(registry, approvals, out_dir=frozen_dir / "v2", version="v2")

    registry["a3"]["protocolo"]["amendments"].append(AMENDMENT)
    execution["protocol_version"] = VERSION
    approvals = approve(registry, approvals, 3, approver="Teste")
    with pytest.raises(ValueError, match="já foi congelada"):
        freeze(registry, approvals, out_dir=frozen_dir / "v1-bis", version=VERSION)

    execution["protocol_version"] = "v2"
    approvals = approve(registry, approvals, 3, approver="Teste")
    manifest = freeze(registry, approvals, out_dir=frozen_dir / "v2", version="v2")
    assert manifest["amendments"][-1] == AMENDMENT


def test_freeze_rechecks_gate_3_after_a_new_gate_2_approval(tmp_path, registry, clean_tree):
    approvals = approve_all(registry)
    card = next(
        card
        for card in registry["a2"]["metodos"]
        if card["eligible_for_a5"] and card["compatibility"] != "incompativel_com_perfil"
    )
    card["identifier"]["label"] += "-novo"  # its U26 expectation is now missing
    approvals = approve(registry, approvals, 2, approver="Teste")

    with pytest.raises(ValueError, match="O Gate 3 tem .* falta a expectativa prévia"):
        freeze(registry, approvals, out_dir=tmp_path / "v1", version=VERSION)
