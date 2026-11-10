import json
import re
from copy import deepcopy
from dataclasses import replace
from pathlib import Path

import pytest

from sandbox_aero.cli import main
from sandbox_aero.study.adequacy import RECOMMENDED_ACTION
from sandbox_aero.study.protocol_freeze import FROZEN_CONFIG, freeze_manifest
from sandbox_aero.study.protocol_registry import export_a3_config, load_registry
from sandbox_aero.study.protocol_report import (
    A4_FILE,
    A5_FILE,
    EXPECTATIONS_FILE,
    METHODOLOGY_FILE,
    a5_verdict,
    load_report_inputs,
    report_files,
    write_report,
)
from sandbox_aero.study.protocol_runs import evaluation_summary
from sandbox_aero.study.run_outputs import artifact_hashes, write_new_json

ROOT = Path(__file__).parents[2]
DEMO = ROOT / "examples" / "estudo-demonstracao.json"
SCENARIO_01 = ROOT / "examples" / "estudo-cenario-01.json"
SCENARIO_01_FROZEN = ROOT / "methodology" / "fuel-route" / "a3-campanha-principal-config.json"
OUTPUTS = ROOT / "outputs"
OFFICIAL = OUTPUTS / "pos-resultado-campanha-principal" / "campanha-principal-20261020"
OFFICIAL_RUN = OUTPUTS / "campanha-principal-20261020"
OFFICIAL_EVALUATION = OUTPUTS / "campanha-principal-20261020-avaliacao"
TRANSFER = "Texto do U24 no registro de teste: não vale fora desta bancada."
TODAY = "2026-10-25"


def freeze_folder(folder, registry, config):
    """Stands for ``freeze``, which needs a clean Git tree: same files and manifest."""
    folder.mkdir(parents=True)
    write_new_json(folder / FROZEN_CONFIG, config)
    approvals = {
        str(gate): {"gate": gate, "approver": "teste", "approved_at": TODAY, "section_hash": ""}
        for gate in (1, 2, 3)
    }
    manifest = freeze_manifest(
        registry,
        approvals,
        version="v1",
        created_at=TODAY,
        provenance={"revision": "test"},
        file_hashes=artifact_hashes(folder, [FROZEN_CONFIG]),
        repository_hashes={},  # the generator does not read them
    )
    write_new_json(folder / "manifest.json", manifest)
    return folder


@pytest.fixture(scope="module")
def demo(tmp_path_factory):
    """Demonstration study with a test ``r``, 4 campaigns, run and evaluated by the CLI."""
    root = tmp_path_factory.mktemp("estudo")
    registry = load_registry(DEMO)
    execution = registry["a3"]["execucao"]
    execution["conditions"][0]["reference"] = {
        "value": 1100.0,
        "source": "test value",
        "summary_sha256": None,
    }
    execution["campaigns"]["count"] = 4
    registry["a3"]["protocolo"]["transfer_limits"] = TRANSFER
    frozen = freeze_folder(root / "congelado" / "v1", registry, export_a3_config(registry))
    run, evaluation = root / "rodadas" / "campanha", root / "avaliacoes" / "avaliacao"
    assert (
        main(["study-campaign", "--config", str(frozen / FROZEN_CONFIG), "--output-dir", str(run)])
        == 0
    )
    assert main(["study-evaluate", "--run-dir", str(run), "--output-dir", str(evaluation)]) == 0
    folders = {"run_dir": run, "evaluation_dir": evaluation, "frozen_dir": frozen}
    return registry, folders, load_report_inputs(**folders, registry=registry)


def a5_states(markdown):
    """Per condition section of the A5: candidate label -> A5 state code."""
    sections = []
    for line in markdown.splitlines():
        if re.match(r"## \d+\. ", line):
            sections.append({})
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if sections and len(cells) == 11 and cells[3].startswith("`"):
            sections[-1][cells[0]] = cells[3].strip("`")
    return sections


def terminal_counts(markdown):
    """Per condition section of the A4 §1: label -> executions and terminal state counts."""
    sections = []
    for line in markdown.split("## 2. ")[0].splitlines():
        if line.startswith("### 1."):
            sections.append({})
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if sections and len(cells) == 8 and cells[0] != "Método" and "---" not in cells[0]:
            sections[-1][cells[0]] = tuple(cells[2:7])
    return sections


def counts(rows):
    """Table rows without the first cell, the label of each row."""
    return [row.strip("|").split("|")[1:] for row in rows]


def table_after(markdown, heading):
    """First Markdown table after ``heading``."""
    rest = markdown.split(heading, 1)[1].split("\n|", 1)[1]
    return ("|" + rest).split("\n\n", 1)[0].splitlines()


def test_demo_study_yields_the_four_files_with_one_a5_state_per_eligible_candidate(demo, tmp_path):
    registry, _, inputs = demo
    files = report_files(inputs, generated_on=TODAY)
    paths = write_report(files, tmp_path / "relatorio")

    assert [p.name for p in paths] == [A4_FILE, A5_FILE, EXPECTATIONS_FILE, METHODOLOGY_FILE]
    (nominal,) = a5_states(files[A5_FILE])
    assert set(nominal) == {"C03", "Naive", "AsaPy-inspired"}  # Fixed is outside the A5 scope
    assert set(nominal.values()) <= set(RECOMMENDED_ACTION)
    assert "| Fixed | `fixed_budget_baseline` |" in files[A4_FILE]
    for label, by_condition in registry["a3"]["protocolo"]["prior_expectations"].items():
        assert f"| {label} | {by_condition['nominal']} |" in files[EXPECTATIONS_FILE]
    assert "## nominal" in files[METHODOLOGY_FILE]


def test_the_structured_verdict_has_the_states_and_winners_of_the_a5_file(demo):
    _, folders, inputs = demo
    (nominal,) = a5_states(report_files(inputs, generated_on=TODAY)[A5_FILE])
    (verdict,) = a5_verdict(evaluation_summary(folders["evaluation_dir"]))

    assert verdict.condition == "nominal"
    assert {c.label: c.state for c in verdict.candidates} == nominal
    assert set(verdict.winners) <= set(verdict.adequate)
    assert all(c.selected == (c.label in verdict.winners) for c in verdict.candidates)
    assert {name for c in verdict.candidates for name in c.requirements} <= {"S1", "S2", "accuracy"}


def test_u24_in_the_a5_is_the_text_of_the_frozen_registry(demo):
    registry, folders, inputs = demo
    assert (
        f"- Transferência proibida (U24): {TRANSFER}"
        in report_files(inputs, generated_on=TODAY)[A5_FILE]
    )

    changed = deepcopy(registry)
    changed["a3"]["protocolo"]["transfer_limits"] = "Outro texto, escrito depois do congelamento."
    with pytest.raises(ValueError, match="registro do estudo mudou depois do congelamento"):
        report_files(load_report_inputs(**folders, registry=changed), generated_on=TODAY)


def test_n_max_reached_counted_as_an_s1_success_is_refused_with_the_explanation(demo):
    _, _, inputs = demo
    summary, records = deepcopy(inputs.summary), deepcopy(inputs.record_status_counts)
    method = summary["conditions"][0]["methods"][0]
    n = method["campaigns"]
    method["status_counts"] = {"completed": n - 1, "n_max_reached": 1}
    method["requirements"]["S1"]["successes"] = n
    records["nominal"][method["name"]] = dict(method["status_counts"])

    with pytest.raises(ValueError, match="`n_max_reached` .* nunca como sucesso") as refused:
        report_files(
            replace(inputs, summary=summary, record_status_counts=records), generated_on=TODAY
        )
    assert "bloqueia o A5" in str(refused.value)


def _first_candidate(summary):
    return next(m for m in summary["conditions"][0]["methods"] if m["eligible_for_a5"])


@pytest.mark.parametrize(
    ("field", "change", "message"),
    [
        (
            "snapshot",
            lambda s: s["campaigns"].update(count=5),
            r"\(a3-config.json\) em: campaigns.count",
        ),
        (
            "evaluation_artifact_sha256",
            lambda h: h.update({"summary.json": "0" * 64}),
            "summary.json",
        ),
        ("records_sha256", lambda h: h.update(nominal="0" * 64), "records.jsonl"),
        (
            "record_status_counts",
            lambda c: c["nominal"].update(chow_robbins={}),
            "registros da rodada",
        ),
        (
            "summary",
            lambda s: _first_candidate(s)["a5"].update(recommended_action="x"),
            "mapa fixo",
        ),
        (
            "summary",
            lambda s: s["conditions"][0]["selection"].update(winners=["x"]),
            "seleção condicional",
        ),
    ],
    ids=["config-snapshot", "summary-hash", "records-hash", "status-counts", "action", "selection"],
)
def test_a_divergence_between_data_manifests_and_frozen_a3_blocks_the_a5(
    demo, field, change, message
):
    _, _, inputs = demo
    value = deepcopy(getattr(inputs, field))
    change(value)

    with pytest.raises(ValueError, match=message) as refused:
        report_files(replace(inputs, **{field: value}), generated_on=TODAY)
    assert str(refused.value).endswith("A divergência bloqueia o A5 (v1.0, §7.4).")


def test_writing_into_an_existing_folder_is_refused(tmp_path):
    existing = tmp_path / "relatorio"
    existing.mkdir()

    with pytest.raises(ValueError, match="já existe"):
        write_report({A4_FILE: "# A4\n"}, existing)
    assert list(existing.iterdir()) == []


@pytest.mark.skipif(not OFFICIAL.exists(), reason="outputs/ fica fora do Git")
def test_main_campaign_reproduces_the_official_a5_states_winners_and_counts(tmp_path):
    """Acceptance D5: same A5 states, selection winners and counts as the official files."""
    registry = load_registry(SCENARIO_01)
    frozen = json.loads(SCENARIO_01_FROZEN.read_text(encoding="utf-8"))
    inputs = load_report_inputs(
        run_dir=OFFICIAL_RUN,
        evaluation_dir=OFFICIAL_EVALUATION,
        frozen_dir=freeze_folder(tmp_path / "congelado", registry, frozen),
        registry=registry,
    )
    files = report_files(inputs, generated_on=TODAY)
    a4, a5, assessment = (
        (OFFICIAL / name).read_text(encoding="utf-8")
        for name in (
            "a4-campanha-principal.md",
            "a5-campanha-principal.md",
            "avaliacao-metodologia.md",
        )
    )

    assert a5_states(files[A5_FILE]) == a5_states(a5)
    assert len(a5_states(a5)) == 3 and all(len(section) == 11 for section in a5_states(a5))
    winners = re.compile(r"^- Vencedores: (.+)$", re.MULTILINE)
    assert winners.findall(files[A5_FILE]) == winners.findall(a5)
    assert winners.findall(a5)[0] == "C07."  # nominal; the two adverse conditions have none
    assert table_after(files[A5_FILE], "## Resumo")[-1] == table_after(a5, "## Resumo")[-1]
    assert terminal_counts(files[A4_FILE]) == terminal_counts(a4)
    assert len(terminal_counts(a4)) == 3 and all(
        len(section) == 12 for section in terminal_counts(a4)
    )
    # Counts only: the official file of 2026-10-20 names the practice with the old term.
    assert counts(table_after(files[METHODOLOGY_FILE], "## Contagem de erros")) == counts(
        table_after(assessment, "## Contagem de erros")
    )
