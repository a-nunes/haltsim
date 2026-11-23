import json
from pathlib import Path

import pytest

from sandbox_aero.study.config import parse_study_config
from sandbox_aero.study.protocol_registry import (
    REGISTRY_FILE,
    a3_hash,
    create_study,
    export_a3_config,
    free_study_folder,
    load_registry,
    new_card,
    new_registry,
    save_registry,
    section_hash,
    study_folders_in,
)
from sandbox_aero.study.protocol_schema import A1_FIELDS, CARD_FIELDS, PROTOCOL_FIELDS

REDUCED_CONFIG = Path(__file__).parents[1] / "fixtures" / "study-config-reduced.json"


def card(name, label, *, role="candidate", compatibility="compativel", reason=None):
    result = new_card()
    result |= {
        "identifier": {"name": name, "label": label},
        "family": "absolute",
        "role": role,
        "compatibility": compatibility,
        "eligible_for_a5": role != "fixed_budget_baseline",
        "parameters": {},
    }
    result["justificativas"]["compatibility"] = reason
    return result


def registry_from_config(raw):
    """Registry whose A2 cards and A3 execution hold exactly the given configuration."""
    registry = new_registry()
    registry["a3"]["execucao"] = {
        key: value for key, value in raw.items() if key not in {"methods", "excluded_methods"}
    }
    for method in raw["methods"]:
        registry["a2"]["metodos"].append(
            card(method["name"], method["label"], role=method["role"])
            | {key: method[key] for key in ("family", "eligible_for_a5", "parameters")}
        )
    for excluded in raw["excluded_methods"]:
        registry["a2"]["metodos"].append(
            card(
                excluded["name"],
                excluded["label"],
                role=excluded["role"],
                compatibility=excluded["a5_state"],
                reason=excluded["reason"],
            )
            | {"family": excluded["family"]}
        )
    return registry


@pytest.fixture
def reduced():
    return json.loads(REDUCED_CONFIG.read_text(encoding="utf-8"))


def test_new_registry_has_every_schema_field_absent_and_no_cards():
    registry = new_registry()
    for section, specs in (
        (registry["a1"], A1_FIELDS),
        (registry["a3"]["protocolo"], PROTOCOL_FIELDS),
    ):
        assert {spec.key for spec in specs} | {"justificativas"} == set(section)
        assert all(section[spec.key] is None for spec in specs)
    assert set(new_card()) == {spec.key for spec in CARD_FIELDS} | {"justificativas"}
    justifications = registry["a1"]["justificativas"]
    assert "estimand" in justifications and "supported_decision" not in justifications
    assert registry["a2"]["metodos"] == [] and registry["a3"]["execucao"]["conditions"] == []


def test_save_then_load_returns_the_same_registry(tmp_path, reduced):
    registry = registry_from_config(reduced)
    registry["a1"]["estimand"] = "Esperança de fuel_consumed."
    registry["a1"]["justificativas"]["estimand"] = "Meta do estudo."

    path = save_registry(registry, tmp_path / "estudo.json")

    assert load_registry(path) == registry
    assert [p.name for p in tmp_path.iterdir()] == ["estudo.json"]  # no temporary file left


@pytest.mark.parametrize(
    ("path", "edit"),
    [
        ("a1.foo", lambda r: r["a1"].update(foo=1)),
        (
            "a1.justificativas.supported_decision",
            lambda r: r["a1"]["justificativas"].update(
                supported_decision="texto livre não tem justificativa"
            ),
        ),
        ("a2.metodos[1].foo", lambda r: r["a2"]["metodos"][1].update(foo=1)),
        ("a3.execucao.scenario.foo", lambda r: r["a3"]["execucao"]["scenario"].update(foo=1)),
        (
            "a3.execucao.conditions[0].model.block_size",
            lambda r: r["a3"]["execucao"]["conditions"][0]["model"].update(block_size=25),
        ),
        (
            "a3.execucao.requirements.S1.foo",
            lambda r: r["a3"]["execucao"]["requirements"]["S1"].update(foo=1),
        ),
        ("a3.protocolo.foo", lambda r: r["a3"]["protocolo"].update(foo=1)),
        ("bar", lambda r: r.update(bar={})),
    ],
)
def test_load_refuses_an_unknown_key_and_cites_its_path(tmp_path, reduced, path, edit):
    registry = registry_from_config(reduced)
    edit(registry)
    file = tmp_path / "estudo.json"
    file.write_text(json.dumps(registry), encoding="utf-8")

    with pytest.raises(ValueError, match=rf"unknown key {path.replace('[', r'\[')}$"):
        load_registry(file)
    with pytest.raises(ValueError, match="unknown key"):
        save_registry(registry, tmp_path / "other.json")
    assert not (tmp_path / "other.json").exists()


def test_load_refuses_a_wrong_structure(tmp_path):
    file = tmp_path / "estudo.json"
    file.write_text(json.dumps({"a2": {"metodos": {"C03": {}}}}), encoding="utf-8")
    with pytest.raises(ValueError, match="a2.metodos: expected a list"):
        load_registry(file)


def test_export_keeps_card_order_and_moves_incompatible_cards_to_excluded_methods():
    registry = new_registry()
    reason = "Constante crítica exige cerca de 733 execuções, acima de n_max."
    registry["a2"]["metodos"] = [
        card("chow_robbins", "C03"),
        card("sts_relative", "C02", compatibility="incompativel_com_perfil", reason=reason),
        new_card(),  # draft without a role: Gate 2 reports it, the export leaves it out
        card("relative_magnitude", "C01", compatibility="incerta"),
        card("fixed_budget", "Fixed", role="fixed_budget_baseline"),
    ]

    config = export_a3_config(registry)

    assert [m["label"] for m in config["methods"]] == ["C03", "C01", "Fixed"]
    assert config["methods"][0] == {
        "name": "chow_robbins",
        "label": "C03",
        "role": "candidate",
        "family": "absolute",
        "eligible_for_a5": True,
        "parameters": {},
    }
    assert config["excluded_methods"] == [
        {
            "name": "sts_relative",
            "label": "C02",
            "role": "candidate",
            "family": "absolute",
            "a5_state": "incompativel_com_perfil",
            "reason": reason,
        }
    ]
    config["methods"][0]["parameters"]["pilot_size"] = 50
    assert registry["a2"]["metodos"][0]["parameters"] == {}  # the export is a copy


def test_registry_from_the_reduced_fixture_exports_a_config_that_parse_accepts(reduced):
    exported = export_a3_config(registry_from_config(reduced))

    assert exported == reduced
    config, expected = parse_study_config(exported), parse_study_config(reduced)
    assert config.methods == expected.methods
    assert config.excluded_methods == expected.excluded_methods
    assert config.conditions == expected.conditions


def test_a3_hash_ignores_indentation_and_key_order_but_not_values(tmp_path, reduced):
    registry = registry_from_config(reduced)
    original = a3_hash(registry)
    rewritten = tmp_path / "estudo.json"
    rewritten.write_text(json.dumps(registry, indent=7, sort_keys=True), encoding="utf-8")

    assert a3_hash(load_registry(rewritten)) == original
    assert len(original) == 64

    registry["a3"]["execucao"]["campaigns"]["count"] = 3
    assert a3_hash(registry) != original


def test_section_hash_changes_only_with_its_own_section(reduced):
    registry = registry_from_config(reduced)
    before = {section: section_hash(registry, section) for section in ("a1", "a2", "a3")}

    registry["a2"]["metodos"][0]["identifier"]["label"] = "C01-bis"

    assert section_hash(registry, "a1") == before["a1"]
    assert section_hash(registry, "a3") == before["a3"]
    assert section_hash(registry, "a2") != before["a2"]
    with pytest.raises(ValueError, match="aprovacoes"):
        section_hash(registry, "aprovacoes")


def test_create_study_writes_the_registry_in_a_new_folder_and_refuses_an_existing_one(tmp_path):
    folder = tmp_path / "estudos" / "novo"
    path = create_study(new_registry(), folder)
    assert path == folder / REGISTRY_FILE
    assert load_registry(path) == new_registry()
    with pytest.raises(ValueError, match="já existe"):
        create_study(new_registry(), folder)
    with pytest.raises(ValueError, match="unknown key extra"):
        create_study({**new_registry(), "extra": 1}, tmp_path / "invalido")
    assert not (tmp_path / "invalido").exists()  # an invalid registry leaves no folder


def test_a_new_study_folder_takes_the_first_free_name_and_the_list_shows_only_studies(tmp_path):
    work = tmp_path / "estudos"
    assert study_folders_in(work) == ()
    assert free_study_folder(work, "demo") == work / "demo"
    create_study(new_registry(), free_study_folder(work, "demo"))
    create_study(new_registry(), free_study_folder(work, "demo"))
    (work / "demo-3").mkdir()  # a folder without a registry is not a study, but it is taken
    assert free_study_folder(work, "demo") == work / "demo-4"
    assert study_folders_in(work) == (work / "demo", work / "demo-2")
