"""A4, A5, expectations × result (U26) and methodology assessment in Markdown.

The capability of the former ``render_results.py`` (outside Git) now lives in the package
("o legado sai, a capacidade fica"; no LaTeX). The numbers come only from the files of a
run and of its evaluation (``study-evaluate``): nothing here recalculates the evaluation.
U24 and U26 come from the frozen study registry, not from constants.

``load_report_inputs`` reads the files once. ``check_report_inputs`` turns every
divergence between data, manifests, summary and frozen A3 into a ``ValueError``: it
blocks the A5 (v1.0 §7.4). The ``render_*`` functions are pure; ``report_files`` checks,
then renders the four files, and ``write_report`` writes them into a new folder.
``generate_report`` runs the three for one evaluation; ``a5_overview`` summarizes it.
"""

import json
from collections import Counter
from collections.abc import Iterable, Mapping, Sequence
from copy import deepcopy
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from sandbox_aero.study.adequacy import (
    ADEQUATE,
    INADEQUATE,
    INCOMPATIBLE,
    INSUFFICIENT_EVIDENCE,
    NO_A5_TECHNICALLY_INVALID,
    RECOMMENDED_ACTION,
    SelectionCandidate,
    decide_a5,
    select_conditionally,
    tolerance_caveat,
)
from sandbox_aero.study.campaign_events import (
    COMPLETED_STATUS,
    STATISTICAL_STATUSES,
    MethodRecord,
)
from sandbox_aero.study.campaign_run import (
    CONFIG_SNAPSHOT,
    MANIFEST,
    load_condition_records,
    load_run_config,
)
from sandbox_aero.study.config import StudyConfig
from sandbox_aero.study.evaluation import FIXED_BUDGET_METHOD
from sandbox_aero.study.methodology_assessment import ASAPY_METHODS, assess_methodology
from sandbox_aero.study.protocol_freeze import FROZEN_CONFIG
from sandbox_aero.study.protocol_registry import a3_hash
from sandbox_aero.study.protocol_runs import SUMMARY
from sandbox_aero.study.requirement_rules import (
    FAILS,
    INCONCLUSIVE,
    MEETS,
    MEETS_WITH_TOLERANCE,
    RateRequirement,
)
from sandbox_aero.study.run_outputs import sha256_file, write_new_text

RECORDS = "records.jsonl"
A4_FILE = "a4.md"
A5_FILE = "a5.md"
EXPECTATIONS_FILE = "expectativas-vs-resultado.md"
METHODOLOGY_FILE = "avaliacao-metodologia.md"
STATISTICAL_ORDER = (COMPLETED_STATUS, "n_max_reached", "budget_insufficient")
OUTCOME = {
    MEETS: "atende",
    MEETS_WITH_TOLERANCE: "atende com ressalva",
    FAILS: "falha",
    INCONCLUSIVE: "inconclusivo",
}
REQUIREMENT = {
    "S1": "Taxa de conclusão (S1)",
    "S2": "Incerteza declarada (S2)",
    "accuracy": "Exatidão",
}
STATE_WORD = {
    ADEQUATE: "adequado",
    INADEQUATE: "inadequado",
    INSUFFICIENT_EVIDENCE: "evidência insuficiente",
    INCOMPATIBLE: "incompatível",
}
REASON_PT = (
    ("all S requirements met", "todos os requisitos de adequação atendidos"),
    ("conclusive failure", "falha conclusiva"),
    ("not judgeable", "não julgável"),
    ("accuracy", "exatidão"),
    ("declared incompatible with the profile (A2)", "declarado incompatível com o perfil (A2)"),
)
# Forms of decision of the methodology assessment: research evaluation, not a contract item
# (v1.0 §3). The practice name follows the dissertation (glossary B11).
ASSESSMENT_FORMS = {
    "methodology": "Metodologia (requisitos antes do custo)",
    "practice_asapy_always": "Prática 1: regra disponível na AsaPy",
    "practice_trust_the_criterion": "Prática 2: confiar no critério",
    "ablation_without_wilson": "Ablação 1: sem Wilson",
    "ablation_without_s_before_p": "Ablação 2: sem “requisitos antes do custo”",
    "ablation_without_adverse_conditions": "Ablação 3: sem condições adversas",
}
_MISSING = object()


@dataclass(frozen=True)
class ReportInputs:
    """Files of a run, of its evaluation and of the frozen A3, read once.

    The ``*_sha256`` fields hold the hash of each file as read now (``None`` when the file
    is missing); the checks compare them with the hashes that the manifests recorded.
    """

    run_dir: Path
    evaluation_dir: Path
    frozen_dir: Path
    config: StudyConfig
    run_manifest: dict[str, Any]
    snapshot: dict[str, Any]
    summary: dict[str, Any]
    evaluation_manifest: dict[str, Any]
    frozen_config: dict[str, Any]
    frozen_manifest: dict[str, Any]
    registry_sha256: str
    protocol: dict[str, Any]
    evaluation_artifact_sha256: dict[str, str | None]
    evaluation_manifest_sha256: str
    run_manifest_sha256: str
    records_sha256: dict[str, str | None]
    frozen_config_sha256: str
    record_status_counts: dict[str, dict[str, dict[str, int]]]
    interrupted_campaigns: dict[str, int]
    generator_sha256: str

    @property
    def prefix(self) -> int:
        return self.evaluation_manifest["inputs"]["campaign_prefix"]

    @property
    def labels(self) -> dict[str, str]:
        return _labels(self.summary)


def load_report_inputs(
    *, run_dir: Path, evaluation_dir: Path, frozen_dir: Path, registry: Mapping[str, Any]
) -> ReportInputs:
    """Read the run, its evaluation, the frozen ``a3-config.json`` and its manifest.

    ``registry`` is the study registry; its A3 hash must match the frozen manifest, so
    U24 and U26 are the frozen ones. Status counts come from the campaign records.
    """
    config, run_manifest = load_run_config(run_dir)
    evaluation_manifest = _read(evaluation_dir / MANIFEST)
    prefix = evaluation_manifest["inputs"]["campaign_prefix"]
    conditions = run_manifest["conditions"]
    return ReportInputs(
        run_dir=run_dir,
        evaluation_dir=evaluation_dir,
        frozen_dir=frozen_dir,
        config=config,
        run_manifest=run_manifest,
        snapshot=_read(run_dir / CONFIG_SNAPSHOT),
        summary=_read(evaluation_dir / SUMMARY),
        evaluation_manifest=evaluation_manifest,
        frozen_config=_read(frozen_dir / FROZEN_CONFIG),
        frozen_manifest=_read(frozen_dir / MANIFEST),
        registry_sha256=a3_hash(registry),
        protocol=deepcopy(dict(registry["a3"]["protocolo"])),
        evaluation_artifact_sha256={
            name: _sha256(evaluation_dir / name) for name in evaluation_manifest["artifacts"]
        },
        evaluation_manifest_sha256=sha256_file(evaluation_dir / MANIFEST),
        run_manifest_sha256=sha256_file(run_dir / MANIFEST),
        records_sha256={name: _sha256(run_dir / name / RECORDS) for name in conditions},
        frozen_config_sha256=sha256_file(frozen_dir / FROZEN_CONFIG),
        record_status_counts={
            c.name: _status_counts(load_condition_records(run_dir, c.name, prefix))
            for c in config.conditions
        },
        interrupted_campaigns={
            name: len(list((run_dir / name / "campaigns").glob("*.interrupted-*")))
            for name in conditions
        },
        generator_sha256=sha256_file(Path(__file__)),
    )


def report_files(inputs: ReportInputs, *, generated_on: str) -> dict[str, str]:
    """The four Markdown files by name, after the checks; a divergence blocks all of them."""
    check_report_inputs(inputs)
    return {
        A4_FILE: render_a4(inputs, generated_on=generated_on),
        A5_FILE: render_a5(inputs, generated_on=generated_on),
        EXPECTATIONS_FILE: render_expectations(inputs),
        METHODOLOGY_FILE: render_methodology_assessment(inputs),
    }


def generate_report(
    *,
    evaluation_dir: Path,
    frozen_dir: Path,
    registry: Mapping[str, Any],
    out_dir: Path,
    generated_on: str,
) -> list[Path]:
    """Check an evaluation and write its four files into the new folder ``out_dir``.

    The run is the one that the evaluation manifest names; a divergence blocks the A5
    before anything is written.
    """
    run_dir = Path(_read(evaluation_dir / MANIFEST)["inputs"]["run_dir"])
    if not run_dir.is_absolute():  # a relative path would depend on the current directory
        raise ValueError(
            f"O manifesto da avaliação guarda a rodada sem caminho absoluto: {run_dir}."
        )
    inputs = load_report_inputs(
        run_dir=run_dir, evaluation_dir=evaluation_dir, frozen_dir=frozen_dir, registry=registry
    )
    return write_report(report_files(inputs, generated_on=generated_on), out_dir)


def write_report(files: Mapping[str, str], out_dir: Path) -> list[Path]:
    """Write ``files`` into the new folder ``out_dir``; an existing folder is refused."""
    if out_dir.exists():
        raise ValueError(f"A pasta {out_dir} já existe. Escolha uma pasta nova.")
    out_dir.mkdir(parents=True)
    return [write_new_text(out_dir / name, text) for name, text in files.items()]


# --- Checks (v1.0 §7.4: an unresolved divergence blocks the A5) ------------------------


def check_report_inputs(inputs: ReportInputs) -> None:
    """Raise ``ValueError`` on the first divergence between data, manifests and frozen A3."""
    _check_frozen_a3(inputs)
    _check_hashes(inputs)
    if inputs.summary["protocol_version"] != inputs.run_manifest["protocol_version"]:
        _block("A versão do contrato do summary.json difere da versão do manifesto da rodada.")
    for condition in inputs.summary["conditions"]:
        _check_condition(inputs, condition)
    _check_methodology_assessment(inputs)


def _block(message: str) -> None:
    raise ValueError(f"{message} A divergência bloqueia o A5 (v1.0, §7.4).")


def _check_frozen_a3(inputs: ReportInputs) -> None:
    differences = _differences(
        _without_status(inputs.snapshot), _without_status(inputs.frozen_config)
    )
    if differences:
        _block(
            f"A configuração da rodada ({CONFIG_SNAPSHOT}) difere do contrato congelado "
            f"({FROZEN_CONFIG}) em: {', '.join(differences)}."
        )
    if inputs.frozen_config_sha256 != inputs.frozen_manifest["files"][FROZEN_CONFIG]:
        _block(f"O {FROZEN_CONFIG} mudou depois do congelamento.")
    if inputs.registry_sha256 != inputs.frozen_manifest["a3_sha256"]:
        _block(
            "O registro do estudo mudou depois do congelamento (SHA-256 do A3). O U24 e o U26 "
            "precisam vir do registro congelado."
        )


def _check_hashes(inputs: ReportInputs) -> None:
    manifest = inputs.evaluation_manifest
    for name, recorded in manifest["artifacts"].items():
        if inputs.evaluation_artifact_sha256[name] != recorded:
            _block(f"O {name} da avaliação difere do SHA-256 do manifesto da avaliação.")
    if inputs.run_manifest_sha256 != manifest["inputs"]["run_manifest_sha256"]:
        _block("O manifesto da rodada mudou depois da avaliação.")
    for name, state in inputs.run_manifest["conditions"].items():
        if "records_sha256" in state and inputs.records_sha256[name] != state["records_sha256"]:
            _block(f"O {name}/{RECORDS} difere do SHA-256 do manifesto da rodada.")


def _check_condition(inputs: ReportInputs, condition: Mapping[str, Any]) -> None:
    name, count = condition["condition"], condition["campaign_count"]
    state = inputs.run_manifest["conditions"][name]
    if count != inputs.prefix:
        _block(f"{name}: a avaliação tem {count} campanhas; o manifesto dela diz {inputs.prefix}.")
    excluded = {e["name"] for e in inputs.snapshot.get("excluded_methods", [])}
    if {e["name"] for e in condition["excluded_methods"]} != excluded:
        _block(f"{name}: os métodos excluídos diferem da configuração da rodada.")
    if inputs.prefix == inputs.run_manifest["campaign_count"] == state["completed_campaigns"]:
        executions = sum(m["cost"]["total"] for m in condition["methods"])
        if executions != state["scenario_calls"]:
            _block(
                f"{name}: a soma das execuções dos métodos ({executions}) difere das "
                f"execuções do manifesto da rodada ({state['scenario_calls']})."
            )
    records = inputs.record_status_counts[name]
    version = inputs.summary["protocol_version"]
    for method in condition["methods"]:
        where = f"{name}, {method['label']}"
        _check_method(
            method,
            count,
            records.get(method["name"], {}),
            where,
            version,
            inputs.config.rules.accuracy,
        )
    for method in condition["excluded_methods"]:
        a5 = method["a5"]
        if a5["state"] != INCOMPATIBLE or method["executed"]:
            _block(
                f"{name}, {method['label']}: um método excluído precisa ser incompatível e "
                "não rodar."
            )
        if a5["recommended_action"] != RECOMMENDED_ACTION[INCOMPATIBLE]:
            _block(f"{name}, {method['label']}: a ação recomendada difere do mapa fixo.")
    candidates = [
        SelectionCandidate(m["name"], m["a5"]["state"], m["cost"]["total"], count)
        for m in condition["methods"]
        if m["eligible_for_a5"]
    ]
    if list(select_conditionally(candidates)) != condition["selection"]["winners"]:
        _block(f"{name}: os vencedores da seleção condicional diferem da regra do U11.")


def _check_method(
    method: Mapping[str, Any],
    count: int,
    recorded: Mapping[str, int],
    where: str,
    version: str,
    accuracy: RateRequirement,
) -> None:
    counts = method["status_counts"]
    if not sum(counts.values()) == method["campaigns"] == count:
        _block(f"{where}: a soma dos estados terminais difere do número de campanhas.")
    if counts != recorded:
        _block(f"{where}: os estados terminais do summary.json diferem dos registros da rodada.")
    successes = method["requirements"]["S1"]["successes"]
    completed = counts.get(COMPLETED_STATUS, 0)
    if successes != completed:
        _block(
            f"{where}: o S1 tem {successes} sucessos, mas só {completed} campanhas terminaram em "
            "`completed`. `n_max_reached` e `budget_insufficient` contam como falha no S1, "
            "nunca como sucesso."
        )
    if any(judgement["total"] != count for judgement in method["requirements"].values()):
        _block(f"{where}: o total de um requisito de adequação difere do número de campanhas.")
    a5 = method["a5"]
    expected = decide_a5(
        eligible=method["eligible_for_a5"],
        compatible=True,
        technically_valid=method["technically_valid"],
        requirements={key: j["outcome"] for key, j in method["requirements"].items()},
        accuracy=accuracy,
    )
    if (a5["state"], a5["reason"], a5["limitations"]) != (
        expected.state,
        expected.reason,
        list(expected.limitations),
    ):
        _block(f"{where}: o estado da declaração difere da ordem decisória da Etapa 5.")
    if a5["state"] is not None:
        if a5["recommended_action"] != RECOMMENDED_ACTION[a5["state"]]:
            _block(f"{where}: a ação recomendada difere do mapa fixo.")
        if a5["contract_version"] != version:
            _block(f"{where}: a versão do contrato da declaração de adequação difere da avaliação.")


def _check_methodology_assessment(inputs: ReportInputs) -> None:
    expected = json.loads(json.dumps(assess_methodology(inputs.config, inputs.summary)))
    if expected != inputs.summary["methodology_assessment"]:
        _block("A avaliação da metodologia do summary.json difere da regra do código.")


def _differences(a: Any, b: Any, path: str = "") -> list[str]:
    """Dotted paths where two JSON values differ; a missing key differs from ``null``."""
    if isinstance(a, dict) and isinstance(b, dict):
        return [
            difference
            for key in sorted(a.keys() | b.keys())
            for difference in _differences(
                a.get(key, _MISSING), b.get(key, _MISSING), f"{path}.{key}" if path else key
            )
        ]
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        return [
            d
            for i, pair in enumerate(zip(a, b, strict=True))
            for d in _differences(*pair, f"{path}[{i}]")
        ]
    return [] if a == b else [path or "(configuração inteira)"]


def _without_status(config: Mapping[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in config.items() if key != "status"}


# --- A4 ---------------------------------------------------------------------------------


def render_a4(inputs: ReportInputs, *, generated_on: str) -> str:
    """A4: provenance, run, terminal states and results per condition and method."""
    s, em, run = inputs.summary, inputs.evaluation_manifest, inputs.run_manifest
    records = "; ".join(
        f"{name}: `{state.get('records_sha256', 'ausente')}`"
        for name, state in run["conditions"].items()
    )
    frozen = inputs.frozen_manifest
    out = [
        f"# Registro de resultados (A4): contrato `{s['protocol_version']}`, rascunho gerado",
        "",
        "Rascunho gerado pelo HaltSim. O autor revisa o texto. Os números vêm só dos arquivos "
        "listados abaixo.",
        "",
        "| Campo | Valor |",
        "|---|---|",
        f"| Data da geração | {generated_on} |",
        f"| Versão do contrato | `{s['protocol_version']}` |",
        f"| Contrato congelado (A3) | `{frozen['version']}`, em `{inputs.frozen_dir}`; "
        f"SHA-256 do A3 `{frozen['a3_sha256']}` (confere) |",
        f"| Rodada | `{inputs.run_dir}` (status `{run['status']}`) |",
        f"| Avaliação | `{inputs.evaluation_dir}` (concluída em {em['completed_at']}) |",
        f"| Revisão do código na rodada | `{run['code']['revision']}` ({_tree(run['code'])}) |",
        f"| Revisão do código na avaliação | `{em['code']['revision']}` ({_tree(em['code'])}) |",
        f"| Comando da avaliação | `{em['inputs']['command']}` |",
        f"| SHA-256 do manifesto da rodada | `{em['inputs']['run_manifest_sha256']}` (confere) |",
        f"| SHA-256 da configuração | `{run['config_sha256']}` |",
        f"| SHA-256 de `{SUMMARY}` | `{em['artifacts'][SUMMARY]}` (confere) |",
        f"| SHA-256 de `table.csv` | `{em['artifacts'].get('table.csv', 'ausente')}` |",
        f"| SHA-256 do manifesto da avaliação | `{inputs.evaluation_manifest_sha256}` |",
        f"| SHA-256 de `{RECORDS}` | {records} |",
        f"| Sementes | semente-mestra {run['master_seed']}; propósito {run['campaign_purpose']}; "
        f"chave `{run['spawn_key']}` |",
        f"| Modo e custo | `{run['evaluation_mode']}`; custo `{run['cost_status']}` em "
        f"`{run['cost_unit']}`; retentativas automáticas: {run['automatic_retries']} |",
        f"| Gerador | `sandbox_aero.study.protocol_report`, SHA-256 `{inputs.generator_sha256}` |",
        "",
        *_a4_run(inputs),
    ]
    for condition in s["conditions"]:
        out += ["", *_a4_terminal_states(condition)]
    out += ["", "## 2. Resultados por condição"]
    for condition in s["conditions"]:
        out += ["", *_a4_condition(inputs, condition)]
    invalid = [
        f"{m['label']} ({c['condition']})"
        for c in s["conditions"]
        for m in c["methods"]
        if not m["technically_valid"]
    ]
    out += [
        "",
        "## 3. Falhas e desvios",
        "",
        f"- Erro registrado no manifesto da rodada: {run.get('error') or 'nenhum'}.",
        f"- Combinações tecnicamente inválidas: {', '.join(invalid) or 'nenhuma'}.",
        "- Desvios do contrato: **lacuna**. O autor registra aqui.",
        "",
        "## 4. Resumo interpretativo",
        "",
        "**Lacuna.** O autor escreve a interpretação limitada depois de conferir os números.",
        "",
    ]
    return "\n".join(out)


def _a4_run(inputs: ReportInputs) -> list[str]:
    run = inputs.run_manifest
    evaluated = {c["condition"] for c in inputs.summary["conditions"]}
    out = [
        "## 1. Rodada",
        "",
        f"Status da rodada: `{run['status']}`. Campanhas planejadas por condição: "
        f"{_integer(run['campaign_count'])}. Campanhas avaliadas por condição: "
        f"{_integer(inputs.prefix)}.",
        "",
        "| Tentativa | Início (UTC) | Fim (UTC) | Duração | Status | Pico de RSS |",
        "|---|---|---|---|---|---|",
    ]
    for number, attempt in enumerate(run["attempts"], 1):
        finished = attempt.get("finished_at")
        took = (
            _duration(
                (
                    datetime.fromisoformat(finished) - datetime.fromisoformat(attempt["started_at"])
                ).total_seconds()
            )
            if finished
            else "—"
        )
        rss = f"{_num(attempt['peak_rss_kib'] / 1024)} MiB" if "peak_rss_kib" in attempt else "—"
        out.append(
            f"| {number} | {attempt['started_at']} | {finished or '—'} | {took} | "
            f"`{attempt['status']}` | {rss} |"
        )
    out += ["", "Comandos das tentativas:", ""]
    out += [f"{n}. `{a['command']}`" for n, a in enumerate(run["attempts"], 1)]
    out += [
        "",
        "| Condição | `n_max` | Campanhas realizadas | Avaliadas | Execuções | Tempo | "
        "Campanhas interrompidas e refeitas |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for name, state in run["conditions"].items():
        count = _integer(inputs.prefix) if name in evaluated else "0 (fora da avaliação)"
        out.append(
            f"| {name} | {state['n_max']} | {_integer(state['completed_campaigns'])} | {count} | "
            f"{_integer(state['scenario_calls'])} | {_duration(state['elapsed_seconds'])} | "
            f"{inputs.interrupted_campaigns[name]} |"
        )
    return out


def _a4_terminal_states(condition: Mapping[str, Any]) -> list[str]:
    n = condition["campaign_count"]
    out = [
        f"### 1.{condition['index'] + 1} Estados terminais: {condition['condition']}",
        "",
        "`n_max_reached` e `budget_insufficient` contam como não conclusão na taxa de "
        "conclusão (S1). Eles nunca contam como sucesso. Outros estados são falhas técnicas.",
        "",
        "| Método | Papel | Execuções | `completed` | `n_max_reached` | `budget_insufficient` | "
        "Outros (técnicos) | Validade técnica |",
        "|---|---|---:|---:|---:|---:|---|---|",
    ]
    for m in condition["methods"]:
        counts = m["status_counts"]
        other = "; ".join(
            f"`{k}` {_share(counts[k], n)}" for k in counts if k not in STATISTICAL_STATUSES
        )
        cells = " | ".join(_share(counts.get(k, 0), n) for k in STATISTICAL_ORDER)
        validity = "válido" if m["technically_valid"] else "**inválido**"
        out.append(
            f"| {m['label']} | `{m['role']}` | {_integer(m['cost']['total'])} | {cells} | "
            f"{other or '0'} | {validity} |"
        )
    for e in condition["excluded_methods"]:
        out.append(
            f"| {e['label']} | `{e['role']}` | não rodou | — | — | — | — | `{e['a5']['state']}` |"
        )
    return out


def _a4_condition(inputs: ReportInputs, condition: Mapping[str, Any]) -> list[str]:
    state = inputs.run_manifest["conditions"][condition["condition"]]
    reference = state["reference"]
    epsilon = inputs.summary["rules"]["relative_precision"]
    out = [
        f"### 2.{condition['index'] + 1} {condition['condition']}",
        "",
        f"Referência `r = {_num(condition['reference'], 4)}`. Fonte: `{reference['source']}` "
        f"(SHA-256 `{reference['summary_sha256']}`). Semi-largura alvo "
        f"`d = {_num(condition['half_width_target'])}` ({_num(epsilon)} · r). "
        f"`n_max = {condition['n_max']}`. Campanhas: {_integer(condition['campaign_count'])} "
        f"por método. Modelo: `{json.dumps(state['model'])}`.",
    ]
    fixed = inputs.labels.get(FIXED_BUDGET_METHOD, FIXED_BUDGET_METHOD)
    for m in condition["methods"]:
        out += ["", *_method_table(m, condition["campaign_count"], fixed)]
    for e in condition["excluded_methods"]:
        out += [
            "",
            f"#### {e['label']} (`{e['name']}`): não rodou",
            "",
            f"Estado `{e['a5']['state']}`, sem rodar. Motivo, no texto da configuração: "
            f"{e['a5']['reason']}.",
        ]
    return out


def _method_table(m: Mapping[str, Any], n: int, fixed: str) -> list[str]:
    rows = [
        f"#### {m['label']} (`{m['name']}`; papel `{m['role']}`; família `{m['family']}`)",
        "",
        "| Item | Observado | Intervalo 95% | Resultado |",
        "|---|---|---|---|",
    ]
    for key, j in m["requirements"].items():
        thresholds = (j["target"], j["tolerance"])
        rate = f"{_integer(j['successes'])}/{_integer(j['total'])} = {_pct(j['rate'], thresholds)}"
        rows.append(
            f"| {REQUIREMENT[key]} | {rate} | Wilson {_wilson(j)} | {OUTCOME[j['outcome']]} |"
        )
    diagnostics = m["diagnostics"]
    containment = diagnostics["conditional_containment"]
    if containment is None:
        rows.append(
            "| Contenção condicional (D) | sem intervalo em nenhuma campanha | — | diagnóstico |"
        )
    else:
        low, high = containment["wilson"]
        rows.append(
            f"| Contenção condicional (D) | {_integer(containment['successes'])}/"
            f"{_integer(containment['total'])} = {_pct(containment['rate'])} | "
            f"Wilson [{_pct(low)}; {_pct(high)}] | diagnóstico |"
        )
    available = diagnostics["interval_available"]
    rows.append(
        f"| Intervalo disponível (D) | {_integer(available)}/{_integer(n)} = "
        f"{_pct(available / n)} | — | diagnóstico |"
    )
    cost = m["cost"]
    q = cost["quantiles"]
    rows += [
        f"| Custo médio (execuções, `{cost['cost_status']}`) | {_num(cost['mean']['mean'])} | "
        f"t {_t_interval(cost['mean'])} | — |",
        f"| Custo: mediana e quantis | mediana {_num(cost['median'])}; mín {_num(q['0.0'], 0)}; "
        f"Q1 {_num(q['0.25'])}; Q3 {_num(q['0.75'])}; máx {_num(q['1.0'], 0)} | — | — |",
    ]
    difference = cost["paired_difference_vs_fixed"]
    rows.append(
        f"| Diferença pareada contra {fixed} | "
        + (
            f"{_num(difference['mean'])} | t pareado {_t_interval(difference)} | — |"
            if difference
            else f"não se aplica (o próprio {fixed}, ou {fixed} fora da avaliação) | — | — |"
        )
    )
    error = m["error_vs_reference"]
    if error is None:
        rows.append("| Erro contra `r` | sem estimativa | — | — |")
    else:
        rows += [
            f"| Erro contra `r`, com sinal ({_integer(error['estimates_available'])} "
            "estimativas) | "
            f"{_num(error['signed']['mean'])} | t {_t_interval(error['signed'])} | — |",
            f"| Erro absoluto contra `r` | {_num(error['absolute']['mean'])} | "
            f"t {_t_interval(error['absolute'])} | — |",
        ]
    order = list(STATISTICAL_ORDER)
    ranked = sorted(m["status_counts"].items(), key=lambda kv: (order + [kv[0]]).index(kv[0]))
    states = [
        f"`{status}` {_integer(count)} ({_pct(count / n)}{_status_note(status)})"
        for status, count in ranked
    ]
    rows.append(f"| Estados terminais | {'; '.join(states)} | — | — |")
    return rows


def _status_note(status: str) -> str:
    if status == COMPLETED_STATUS:
        return ""
    return ", falha no S1" if status in STATISTICAL_STATUSES else ", verificações técnicas"


# --- A5 ---------------------------------------------------------------------------------


def render_a5(inputs: ReportInputs, *, generated_on: str) -> str:
    """A5: one declaration per eligible candidate and condition, and the selection (U11)."""
    s, run = inputs.summary, inputs.run_manifest
    conditions = s["conditions"]
    rules = s["rules"]["requirements"]
    outside = sorted(
        {m["label"] for c in conditions for m in c["methods"] if not m["eligible_for_a5"]}
    )
    fixed = inputs.labels.get(FIXED_BUDGET_METHOD)
    transfer = inputs.protocol.get("transfer_limits") or "**lacuna**: o U24 está vazio."
    out = [
        f"# Declaração de adequação (A5): contrato `{s['protocol_version']}`, rascunho gerado",
        "",
        f"Contrato: `{s['protocol_version']}`. Gerado em {generated_on} a partir de "
        f"`{inputs.evaluation_dir}`. Uma declaração por candidato elegível e condição.",
        "",
        "## Campos comuns",
        "",
        f"- Perfil da campanha: A1 do contrato congelado `{inputs.frozen_manifest['version']}` "
        f"(`a1.md` em `{inputs.frozen_dir}`).",
        "- Objetivo terminal: semi-largura alvo "
        f"`d = {_num(s['rules']['relative_precision'])} · r` da média.",
        f"- Requisitos de adequação: taxa de conclusão (S1) ≥ {_pct(rules['S1']['target'])} "
        f"(limiar único); incerteza declarada (S2) ≥ "
        f"{_pct(rules['S2']['target'])} (limiar único); exatidão com meta "
        f"{_pct(rules['accuracy']['target'])} e limite tolerado "
        f"{_pct(rules['accuracy']['tolerance'])}. "
        f"Wilson de {_pct(s['rules']['rate_confidence_level'])}.",
        f"- Modo `{run['evaluation_mode']}`. Custo `{run['cost_status']}`, em "
        f"`{run['cost_unit']}`. "
        + (
            f"Base de comparação do custo: {fixed} com o `n_max` da condição."
            if fixed
            else "Sem base de comparação do custo."
        ),
        f"- Sem declaração (fora do escopo): {', '.join(outside) or 'nenhum'}. Esses métodos "
        "ficam só no registro de resultados.",
        f"- Transferência proibida (U24): {transfer}",
        "",
        "## Resumo: estado da declaração por candidato e condição",
        "",
        *_a5_table(s),
    ]
    for c in conditions:
        out += ["", *_a5_condition(inputs, c), "", *_selection_block(inputs, c)]
    out += [
        "",
        "## Limitações adicionais",
        "",
        "**Lacuna.** O autor registra aqui as limitações que a regra automática não cobre.",
    ]
    return "\n".join(out) + "\n"


def a5_overview(summary: Mapping[str, Any]) -> str:
    """Summary of an evaluation for a screen: the A5 state table, with the selection
    winners per condition (the same table as the A5), and the caveats of each candidate."""
    caveats = [
        f"- {c['condition']}, {m['label']}: {'; '.join(m['a5']['limitations'])}."
        for c in summary["conditions"]
        for m in _a5_candidates(c)
        if m["a5"]["limitations"]
    ]
    return "\n".join([*_a5_table(summary), "", "Ressalvas:", "", *(caveats or ["- nenhuma."])])


@dataclass(frozen=True)
class CandidateVerdict:
    """A5 declaration of one candidate in one condition, as a screen shows it.

    ``state`` is the A5 state, or the reason when no A5 is emitted (for example,
    ``technically_invalid``). ``requirements`` maps S1, S2 and accuracy to their outcome
    (``meets``, ``meets_with_tolerance``, ``fails``, ``inconclusive``); an excluded method
    has none.
    """

    label: str
    state: str
    selected: bool
    tolerance_caveat: bool
    limitations: tuple[str, ...]
    requirements: dict[str, str]


@dataclass(frozen=True)
class ConditionVerdict:
    """Conditional selection and candidate declarations of one condition."""

    condition: str
    winners: tuple[str, ...]  # labels of the selected candidates
    adequate: tuple[str, ...]  # labels of the adequate candidates
    candidates: tuple[CandidateVerdict, ...]


def a5_verdict(summary: Mapping[str, Any]) -> tuple[ConditionVerdict, ...]:
    """The A5 declarations of an evaluation in structured form: the same states, winners
    and caveats as the A5 table, for a screen that shows them in its own language."""
    labels = _labels(summary)
    caveat = tolerance_caveat(RateRequirement(**summary["rules"]["requirements"]["accuracy"]))
    verdicts = []
    for c in summary["conditions"]:
        winners = tuple(labels[name] for name in c["selection"]["winners"])
        candidates = tuple(
            CandidateVerdict(
                label=m["label"],
                state=m["a5"]["state"] or m["a5"]["reason"],
                selected=m["label"] in winners,
                tolerance_caveat=caveat in m["a5"]["limitations"],
                limitations=tuple(m["a5"]["limitations"]),
                requirements={
                    name: entry["outcome"] for name, entry in m.get("requirements", {}).items()
                },
            )
            for m in _a5_candidates(c)
        )
        adequate = tuple(v.label for v in candidates if v.state == ADEQUATE)
        verdicts.append(ConditionVerdict(c["condition"], winners, adequate, candidates))
    return tuple(verdicts)


def _a5_table(summary: Mapping[str, Any]) -> list[str]:
    """A5 state per candidate and condition, and the selection winners (U11)."""
    conditions, labels = summary["conditions"], _labels(summary)
    cells: dict[str, list[str]] = {}
    for i, c in enumerate(conditions):
        for m in _a5_candidates(c):
            cells.setdefault(m["label"], ["—"] * len(conditions))[i] = _a5_word(m)
    return [
        "| Candidato | " + " | ".join(c["condition"] for c in conditions) + " |",
        "|---|" + "---|" * len(conditions),
        *(f"| {label} | " + " | ".join(row) + " |" for label, row in cells.items()),
        "| **Seleção condicional** | "
        + " | ".join(
            _label_names(labels, c["selection"]["winners"]) or "nenhum vencedor" for c in conditions
        )
        + " |",
    ]


def _a5_candidates(c: Mapping[str, Any]) -> list[Mapping[str, Any]]:
    """Eligible candidates and excluded methods: the ones with an A5 declaration."""
    return [m for m in c["methods"] if m["eligible_for_a5"]] + c["excluded_methods"]


def _a5_condition(inputs: ReportInputs, c: Mapping[str, Any]) -> list[str]:
    state = inputs.run_manifest["conditions"][c["condition"]]
    out = [
        f"## {c['index'] + 1}. {c['condition']}",
        "",
        f"Condição completa: modelo `{json.dumps(state['model'])}`; `n_max = {c['n_max']}`; "
        f"`r = {_num(c['reference'], 4)}`; `d = {_num(c['half_width_target'])}`; "
        f"{_integer(c['campaign_count'])} campanhas.",
        "",
        "| Candidato | Papel | Família | Estado da declaração | Motivo | Ressalvas | "
        "Ação recomendada | S1 · S2 · exatidão | Custo médio (IC t 95%) | `cost_status` | "
        "Contrato |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for m in c["methods"]:
        if not m["eligible_for_a5"]:
            continue
        a5 = m["a5"]
        requirements = " · ".join(OUTCOME[j["outcome"]] for j in m["requirements"].values())
        cost = f"{_num(m['cost']['mean']['mean'])} {_t_interval(m['cost']['mean'])}"
        action = a5["recommended_action"] or "investigar a falha técnica antes da declaração"
        out.append(
            f"| {m['label']} | `{m['role']}` | `{m['family']}` | `{a5['state'] or a5['reason']}` | "
            f"{_reason_pt(a5['reason'])} | {'; '.join(a5['limitations']) or 'nenhuma'} | "
            f"{action} | {requirements} | "
            f"{cost} | `{a5['cost_status']}` | `{a5['contract_version']}` |"
        )
    for e in c["excluded_methods"]:
        a5 = e["a5"]
        out.append(
            f"| {e['label']} | `{e['role']}` | `{e['family']}` | `{a5['state']}` | "
            f"{_reason_pt(a5['reason'])} (texto da configuração) | "
            f"{'; '.join(a5['limitations']) or 'nenhuma'} | {a5['recommended_action']} | "
            f"não rodou | não rodou | `{a5['cost_status']}` | `{a5['contract_version']}` |"
        )
    return out


def _selection_block(inputs: ReportInputs, c: Mapping[str, Any]) -> list[str]:
    selection = c["selection"]
    winners = selection["winners"]
    labels = inputs.labels
    out = [
        f"### Seleção condicional: {c['condition']}",
        "",
        "Regra (U11): vence o candidato adequado com menor custo médio. Custo médio idêntico é "
        "empate, e todos os empatados vencem. Não há limiar material (`δ = 0`).",
        "",
        f"- Conjunto de comparação: {_names(inputs, selection['comparison_set']) or 'vazio'}.",
    ]
    if not winners:
        return [*out, "- Vencedores: nenhum. Nenhum candidato elegível ficou adequado."]
    out.append(f"- Vencedores: {_names(inputs, winners)}.")
    others = [
        m["name"]
        for m in c["methods"]
        if m["eligible_for_a5"] and m["a5"]["state"] == ADEQUATE and m["name"] not in winners
    ]
    if not others:
        return [*out, "- Não há outro candidato adequado para a diferença pareada."]
    out += [
        "",
        "Diferença pareada de custo (vencedor − outro adequado), só informativa:",
        "",
        "| Vencedor | Outro adequado | Diferença média | IC t pareado 95% |",
        "|---|---|---:|---|",
    ]
    for winner in winners:
        for other in others:
            mean, interval = _paired(c, winner, other)
            span = "—" if interval is None else f"[{_num(interval[0])}; {_num(interval[1])}]"
            out.append(f"| {labels[winner]} | {labels[other]} | {_num(mean)} | {span} |")
    return out


def _paired(c: Mapping[str, Any], a: str, b: str) -> tuple[float, Sequence[float] | None]:
    """Mean paired cost difference ``a − b`` and its t interval, in either stored order."""
    for p in c["pairwise_cost_differences"]:
        if (p["first"], p["second"]) == (a, b):
            return p["mean"], p["interval"]
        if (p["first"], p["second"]) == (b, a):
            interval = p["interval"]
            return -p["mean"], None if interval is None else (-interval[1], -interval[0])
    raise ValueError(f"{c['condition']}: falta a diferença pareada de custo entre {a} e {b}.")


# --- Expectations × result (U26) --------------------------------------------------------


def render_expectations(inputs: ReportInputs) -> str:
    """Each expectation of the frozen U26 next to the observed result, per condition.

    The registry keeps the expectations as text, without a reading rule, so the
    classification is left to the author (strict reading, decision of 2026-10-21).
    A key that is not a method label (for example "Vencedor") faces the selection.
    """
    expectations = inputs.protocol.get("prior_expectations") or {}
    out = [
        f"# Expectativas prévias contra o resultado (U26, contrato "
        f"`{inputs.summary['protocol_version']}`, rascunho gerado)",
        "",
        f"Fonte das expectativas: U26 do contrato congelado `{inputs.frozen_manifest['version']}`, "
        "registrado antes da rodada. Errar uma expectativa não é falha.",
        "",
        "- O registro guarda cada expectativa em texto, sem regra de leitura. A coluna "
        "“Classificação” é **lacuna**: o autor compara o texto com o resultado.",
        "- Classificações possíveis: confere, não confere, sem dado ou sem palpite.",
        "- A leitura é estrita: cada expectativa confere só com o mesmo estado "
        "(regra fixada em 21/10/2026).",
        "- Uma linha sem candidato (por exemplo, “Vencedor”) fica ao lado da seleção condicional.",
    ]
    rows = 0
    for c in inputs.summary["conditions"]:
        name = c["condition"]
        methods = {m["label"]: m for m in c["methods"] if m["eligible_for_a5"]}
        methods |= {e["label"]: e for e in c["excluded_methods"]}
        out += [
            "",
            f"## {name}",
            "",
            "| Linha do U26 | Esperado (texto do U26) | Saiu | Classificação |",
            "|---|---|---|---|",
        ]
        texts = {label: (cells or {}).get(name) for label, cells in expectations.items()}
        for label in [*methods, *(k for k in texts if k not in methods and texts[k])]:
            method = methods.get(label)
            winners = _names(inputs, c["selection"]["winners"]) or "nenhum vencedor"
            got = _observed(method) if method else f"seleção condicional: {winners}"
            text = texts.get(label)
            verdict = "lacuna" if text else "sem expectativa registrada"
            out.append(f"| {label} | {text or '—'} | {got} | {verdict} |")
            rows += bool(text)
    out += ["", "## Contagem", "", f"Linhas com expectativa registrada: {rows}."]
    return "\n".join(out) + "\n"


def _observed(method: Mapping[str, Any]) -> str:
    if "requirements" not in method:  # an excluded method never ran
        return f"{_a5_word(method)}; não rodou"
    r = method["requirements"]
    return (
        f"{_a5_word(method)}; S1 {_pct(r['S1']['rate'])}; S2 {_pct(r['S2']['rate'])}; "
        f"exatidão {_pct(r['accuracy']['rate'])}; "
        f"custo médio {_num(method['cost']['mean']['mean'])}"
    )


# --- Methodology assessment (research evaluation, v1.0 §3) -----------------------------


def render_methodology_assessment(inputs: ReportInputs) -> str:
    """The methodology, the current practices and the ablations, on the same data."""
    s = inputs.summary
    ma = s["methodology_assessment"]
    asapy_name = next((name for name in ASAPY_METHODS if name in inputs.labels), ASAPY_METHODS[-1])
    asapy = inputs.labels.get(asapy_name, asapy_name)
    out = [
        f"# Avaliação da metodologia (avaliação da pesquisa, contrato `{s['protocol_version']}`, "
        "rascunho gerado)",
        "",
        f"Contrato: `{s['protocol_version']}`. Mesmos dados da campanha. Sem rodada nova.",
        "",
        "- Erro de recomendação: critério recomendado com exatidão observada < "
        f"{_pct(s['rules']['requirements']['accuracy']['tolerance'])} na condição.",
        "- Prática 2 (confiar no critério): mais barato entre os critérios estatísticos com S1 "
        f"pontual ≥ {_pct(ma['trust_the_criterion_floor'])}, sem o {asapy}.",
        "- Ablação 3 usa a escolha da condição "
        f"`{ma['ablation_without_adverse_conditions_source']}` em todas as condições.",
        "- “Erro evitado pela metodologia”: esta forma erra, e a metodologia completa não erra.",
    ]
    totals = {
        key: [0, 0, 0, 0] for key in ASSESSMENT_FORMS
    }  # errors, with, without, not applicable
    for c in s["conditions"]:
        decisions = ma["conditions"][c["condition"]]
        base = decisions["methodology"]
        out += [
            "",
            f"## {c['condition']}",
            "",
            "| Forma de decidir | Recomendação | Erro de recomendação | Exatidão | Custo médio | "
            "Muda a decisão? | Erro evitado pela metodologia? |",
            "|---|---|---|---|---:|---|---|",
        ]
        for key, label in ASSESSMENT_FORMS.items():
            outcome = decisions[key]
            recommendation, error, accuracy, cost = _u29_cell(inputs, outcome)
            changes = avoided = "—"
            if key != "methodology" and outcome["applicable"]:
                changes = _yes(outcome["recommendation"] != base["recommendation"])
                avoided = _yes(bool(outcome.get("error")) and not base.get("error"))
            out.append(
                f"| {label} | {recommendation} | {error} | {accuracy} | {cost} | {changes} | "
                f"{avoided} |"
            )
            totals[key][0] += bool(outcome.get("error"))
            column = (1 if outcome["recommendation"] else 2) if outcome["applicable"] else 3
            totals[key][column] += 1
    out += [
        "",
        "## Contagem de erros",
        "",
        "| Forma de decidir | Erros | Condições com recomendação | Sem recomendação | "
        "Não se aplica |",
        "|---|---:|---:|---:|---:|",
    ]
    out += [
        f"| {ASSESSMENT_FORMS[k]} | {e} | {w} | {n} | {x} |" for k, (e, w, n, x) in totals.items()
    ]
    return "\n".join(out) + "\n"


def _u29_cell(inputs: ReportInputs, outcome: Mapping[str, Any]) -> tuple[str, str, str, str]:
    """Recommendation, recommendation error, accuracy and mean cost of one form."""
    if not outcome["applicable"]:
        return "não se aplica", "—", "—", "—"
    recommendation = outcome["recommendation"]
    if not recommendation:
        return "nenhuma", "—", "—", "—"
    labels = inputs.labels
    accuracy = "; ".join(f"{labels[n]} {_pct(v)}" for n, v in outcome["accuracy_rates"].items())
    costs = sorted({_num(v) for v in outcome["mean_costs"].values()})
    return _names(inputs, recommendation), _yes(outcome["error"]), accuracy, _joined(costs)


# --- Reading and formatting -------------------------------------------------------------


def _read(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _sha256(path: Path) -> str | None:
    return sha256_file(path) if path.exists() else None


def _status_counts(records: Iterable[MethodRecord]) -> dict[str, dict[str, int]]:
    counts: dict[str, Counter[str]] = {}
    for record in records:
        counts.setdefault(record.method, Counter())[record.status] += 1
    return {method: dict(counter) for method, counter in counts.items()}


def _a5_word(method: Mapping[str, Any]) -> str:
    a5 = method["a5"]
    if a5["state"] is None:
        return (
            "sem declaração (falha técnica)"
            if a5["reason"] == NO_A5_TECHNICALLY_INVALID
            else "não elegível"
        )
    return STATE_WORD[a5["state"]] + (", com ressalva" if a5["limitations"] else "")


def _names(inputs: ReportInputs, names: Sequence[str]) -> str:
    return _label_names(inputs.labels, names)


def _label_names(labels: Mapping[str, str], names: Sequence[str]) -> str:
    """Labels joined in Portuguese ("A, B e C"); empty for no name."""
    return _joined([labels[name] for name in names]) if names else ""


def _labels(summary: Mapping[str, Any]) -> dict[str, str]:
    return {
        m["name"]: m["label"]
        for c in summary["conditions"]
        for m in c["methods"] + c["excluded_methods"]
    }


def _joined(items: Sequence[str]) -> str:
    items = list(items)
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " e " + items[-1]


def _yes(flag: bool) -> str:
    return "sim" if flag else "não"


def _tree(code: Mapping[str, Any]) -> str:
    porcelain = code.get("status_porcelain")
    if porcelain is None:
        return "estado da árvore desconhecido"
    return "árvore com mudanças" if porcelain else "árvore limpa"


def _reason_pt(text: str) -> str:
    for old, new in REASON_PT:
        text = text.replace(old, new)
    return text


def _num(x: float, digits: int = 2) -> str:
    """Brazilian number format: 1.234,56."""
    return f"{x:,.{digits}f}".replace(",", "\0").replace(".", ",").replace("\0", ".")


def _integer(n: int) -> str:
    return _num(n, 0)


def _pct(x: float, thresholds: Sequence[float] = ()) -> str:
    """Two decimals; more when rounding would cross a decision threshold (92,9995%)."""
    digits = 2
    while digits < 6 and any(
        (float(f"{x * 100:.{digits}f}") >= round(t * 100, 9)) != (x >= t) for t in thresholds
    ):
        digits += 1
    return _num(x * 100, digits) + "%"


def _share(count: int, total: int) -> str:
    return f"{_integer(count)} ({_pct(count / total)})"


def _wilson(judgement: Mapping[str, Any]) -> str:
    thresholds = (judgement["target"], judgement["tolerance"])
    low, high = judgement["wilson"]
    return f"[{_pct(low, thresholds)}; {_pct(high, thresholds)}]"


def _t_interval(estimate: Mapping[str, Any] | None) -> str:
    if estimate is None or estimate["interval"] is None:
        return "—"
    return f"[{_num(estimate['interval'][0])}; {_num(estimate['interval'][1])}]"


def _duration(seconds: float) -> str:
    hours, rest = divmod(round(seconds), 3600)
    minutes, secs = divmod(rest, 60)
    return f"{hours} h {minutes:02d} min {secs:02d} s" if hours else f"{minutes} min {secs:02d} s"
