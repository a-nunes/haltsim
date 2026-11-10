"""Study runs from the assistant: ``study-*`` arguments, study folders and run state.

The core builds the argument lists; the process adapter (``study_app/jobs.py``) runs them,
so the CLI stays the only way to execute a run. Every folder comes from the study folder
received by parameter (``referencia/<nome>/``, ``rodadas/<nome>/``, ``avaliacoes/<nome>/``,
``congelado/<versao>/``, ``logs/``). Every state comes from the files that the commands
write; nothing here recalculates them, deletes them or writes into a run folder.
"""

import json
import os
import sys
from collections.abc import Mapping
from copy import deepcopy
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from sandbox_aero.study.config import ReferenceValue, parse_study_config
from sandbox_aero.study.protocol_freeze import FROZEN_CONFIG
from sandbox_aero.study.protocol_registry import a3_hash, export_a3_config
from sandbox_aero.study.run_outputs import REPOSITORY, sha256_file, write_new_json

# cli.py has no ``__main__`` guard: ``python -m sandbox_aero.cli`` would exit 0 and do nothing.
CLI = (sys.executable, "-c", "import sys; from sandbox_aero.cli import main; sys.exit(main())")
PILOT_PREFIX = "piloto-exploratorio-"
CONFIG_SUFFIX = ".config.json"
MANIFEST = "manifest.json"
SUMMARY = "summary.json"
PRELIMINARY = "preliminary"
COMPLETED = "completed"  # status of a completed run in its manifest
EVALUATIONS = "avaliacoes"
RUNS = "rodadas"


@dataclass(frozen=True)
class StudyFolders:
    """Folder convention of a study; the root is absolute, so the current directory is unused."""

    root: Path

    def __post_init__(self) -> None:
        if not self.root.is_absolute():
            raise ValueError(f"A pasta do estudo precisa de caminho absoluto: {self.root}.")

    def reference(self, name: str) -> Path:
        return self.root / "referencia" / _folder_name(name)

    def run(self, name: str) -> Path:
        return self.root / RUNS / _folder_name(name)

    def pilot(self, name: str) -> Path:
        """Pilot run (Etapa 4, fase piloto): exploratory, marked in the folder name."""
        return self.run(PILOT_PREFIX + _folder_name(name))

    def evaluation(self, name: str) -> Path:
        return self.root / EVALUATIONS / _folder_name(name)

    def report(self, evaluation: str) -> Path:
        """A4, A5, U26 and the methodology assessment of one evaluation, written once."""
        return self.root / "relatorios" / _folder_name(evaluation)

    @property
    def frozen_root(self) -> Path:
        """Frozen A3 versions (Etapa 3): siblings, so a freeze sees the earlier versions."""
        return self.root / "congelado"

    def frozen(self, name: str) -> Path:
        return self.frozen_root / _folder_name(name)

    @property
    def logs(self) -> Path:
        return self.root / "logs"


@dataclass(frozen=True)
class ReferenceStage:
    """One completed stage of a condition reference, read from its ``summary.json``."""

    name: str
    sample_count: int
    mean: float
    relative_half_width: float
    precision_target_met: bool
    summary_path: Path


@dataclass(frozen=True)
class FrozenA3:
    """A frozen A3 version that a run may use: its ``a3-config.json`` matches the manifest."""

    folder: Path
    version: str
    a3_sha256: str
    config: Path
    campaign_count: int
    condition_count: int
    method_count: int


@dataclass(frozen=True)
class RunState:
    """State of a ``study-campaign`` run, read from its ``manifest.json``."""

    status: str
    exploratory: bool
    campaign_count: int
    methods: tuple[str, ...]
    completed_campaigns: dict[str, int]
    elapsed_seconds: float
    error: str | None

    @property
    def completed_pairs(self) -> int:
        """Campaign–method pairs done: a completed campaign holds every method of the run."""
        return sum(self.completed_campaigns.values()) * len(self.methods)

    @property
    def resumable(self) -> bool:
        """``study-resume`` continues any run that is not completed (interrupted or failed)."""
        return self.status != COMPLETED

    @property
    def evaluable(self) -> bool:
        """Only a completed main campaign is evaluated: pilot data stay out (v1.0, Etapa 4)."""
        return self.status == COMPLETED and not self.exploratory


def reference_command(registry: Mapping[str, Any], output_dir: Path) -> list[str]:
    """``study-reference`` for the conditions without ``r``, on the exported A3 configuration.

    The configuration is written once next to the output folder (``<nome>.config.json``).
    """
    config = export_a3_config(registry)
    missing = [c["name"] for c in config["conditions"] if c.get("reference") is None]
    if not missing:
        raise ValueError("Todas as condições já têm r. Não há referência para rodar.")
    path = _write_config(config, output_dir)
    return [
        *CLI,
        "study-reference",
        "--config",
        str(path),
        "--output-dir",
        str(output_dir),
        "--conditions",
        *missing,
    ]


def frozen_a3(folder: Path, manifest: Mapping[str, Any]) -> FrozenA3:
    """The frozen A3 of ``folder``; refuses an ``a3-config.json`` changed after the freeze."""
    config = folder / FROZEN_CONFIG
    if not config.is_file() or sha256_file(config) != manifest["files"].get(FROZEN_CONFIG):
        raise ValueError(
            f"O arquivo {config} não confere com o SHA-256 do manifesto do congelamento. "
            "Uma rodada usa só a configuração congelada."
        )
    study = parse_study_config(json.loads(config.read_text(encoding="utf-8")))
    return FrozenA3(
        folder,
        manifest["version"],
        manifest["a3_sha256"],
        config,
        campaign_count=study.campaign_count,
        condition_count=len(study.conditions),
        method_count=len(study.methods),
    )


def refuse_changed_registry(registry: Mapping[str, Any], frozen: FrozenA3) -> None:
    """The main campaign needs the registry as frozen (v1.0, Etapa 4, piloto).

    A change after the freeze, such as the seed purpose of a pilot run (U08), needs a new
    freeze, with a new U27 entry, before the main campaign.
    """
    if a3_hash(registry) != frozen.a3_sha256:
        raise ValueError(
            f"O registro mudou depois do congelamento da versão {frozen.version} (por exemplo, "
            "o propósito de semente de uma rodada piloto, U08). Antes da campanha principal, "
            "registre a mudança no U27 e congele uma versão nova (v1.0, Etapa 4, piloto)."
        )


def campaign_command(frozen_config: Path, output_dir: Path) -> list[str]:
    """``study-campaign`` of the main campaign, on the frozen ``a3-config.json``."""
    if output_dir.name.startswith(PILOT_PREFIX):
        raise ValueError("A pasta da campanha principal não pode ter o nome de uma rodada piloto.")
    return _campaign_args(frozen_config, output_dir)


def pilot_command(
    registry: Mapping[str, Any], frozen_config: Path, output_dir: Path, *, campaign_count: int
) -> tuple[list[str], dict[str, Any]]:
    """``study-campaign`` of a pilot run, plus the registry with its seed purpose used (U08).

    The pilot configuration is the frozen one with ``campaign_count`` campaigns and a new
    seed purpose, above every purpose already used or planned. The caller saves the
    registry; the A3 section then changes, so the main campaign needs a new freeze.
    """
    if not output_dir.name.startswith(PILOT_PREFIX):
        raise ValueError(f"A pasta da rodada piloto começa com {PILOT_PREFIX}.")
    frozen = json.loads(frozen_config.read_text(encoding="utf-8"))
    used = list(registry["a3"]["protocolo"].get("used_seed_purposes") or [])
    plan = frozen["reference_plan"]
    planned = [plan["preliminary_purpose"], plan["final_purpose"], frozen["campaigns"]["purpose"]]
    purpose = max([*used, *planned]) + 1
    pilot = {**frozen, "campaigns": {"purpose": purpose, "count": campaign_count}}
    parse_study_config(pilot)  # the CLI validation, before anything is written
    path = _write_config(pilot, output_dir)
    updated = deepcopy(dict(registry))
    updated["a3"]["protocolo"]["used_seed_purposes"] = [*used, purpose]
    return _campaign_args(path, output_dir), updated


def resume_command(run_dir: Path) -> list[str]:
    return [*CLI, "study-resume", "--run-dir", str(run_dir)]


def evaluate_command(run_dir: Path, output_dir: Path, *, campaigns: int) -> list[str]:
    if run_dir.name.startswith(PILOT_PREFIX):
        raise ValueError(
            "Os dados da rodada piloto não entram na avaliação final (v1.0, Etapa 4). "
            "Avalie uma rodada da campanha principal."
        )
    return [
        *CLI,
        "study-evaluate",
        "--run-dir",
        str(run_dir),
        "--output-dir",
        str(output_dir),
        "--campaigns",
        str(campaigns),
    ]


def reference_stages(reference_dir: Path, condition: str) -> tuple[ReferenceStage, ...]:
    """Completed stages of one condition, in order; a stage is complete with its manifest."""
    base = reference_dir / condition
    names = [PRELIMINARY, "final", *sorted(p.name for p in base.glob("extension-*"))]
    return tuple(_stage(base / name) for name in names if (base / name / MANIFEST).exists())


def final_reference(reference_dir: Path, condition: str) -> ReferenceStage:
    """Last stage after the preliminary that met the precision target: the source of ``r``."""
    met = [
        stage
        for stage in reference_stages(reference_dir, condition)
        if stage.name != PRELIMINARY and stage.precision_target_met
    ]
    if not met:
        raise ValueError(f"A referência de {condition} ainda não atingiu a meta de precisão.")
    return met[-1]


def fill_reference_from_summary(
    registry: Mapping[str, Any], condition: str, summary_path: Path
) -> dict[str, Any]:
    """New registry with ``r`` of ``condition`` taken from a reference ``summary.json``.

    The source is the path of the summary relative to the repository root.
    """
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    if summary["precision_target_met"] is not True:
        raise ValueError("Este estágio não atingiu a meta de precisão. Use o último estágio.")
    updated = deepcopy(dict(registry))
    for item in updated["a3"]["execucao"]["conditions"]:
        if item["name"] == condition:
            item["reference"] = _reference_value(summary_path)
            return updated
    raise ValueError(f"Condição desconhecida: {condition}.")


def reference_in_use(registry: Mapping[str, Any], condition: str, summary_path: Path) -> bool:
    """Whether ``r`` of ``condition`` is the one that ``summary_path`` would fill."""
    conditions = ((registry.get("a3") or {}).get("execucao") or {}).get("conditions") or []
    current = [c.get("reference") for c in conditions if c.get("name") == condition]
    return bool(current) and current[0] == _reference_value(summary_path)


def _reference_value(summary_path: Path) -> dict[str, Any]:
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    sha256 = sha256_file(summary_path)
    # Relative to the repository root, as in the scenario 01 example; ".." outside it.
    source = os.path.relpath(summary_path.resolve(), REPOSITORY)
    return asdict(ReferenceValue(summary["mean"], source, sha256))


def run_state(run_dir: Path) -> RunState | None:
    """State from the run manifest; ``None`` while the command has not written it."""
    path = run_dir / MANIFEST
    if not path.exists():
        return None
    manifest = json.loads(path.read_text(encoding="utf-8"))
    conditions = manifest["conditions"]
    return RunState(
        status=manifest["status"],
        exploratory=run_dir.name.startswith(PILOT_PREFIX),
        campaign_count=manifest["campaign_count"],
        methods=tuple(manifest["selection"]["methods"]),
        completed_campaigns={name: c["completed_campaigns"] for name, c in conditions.items()},
        elapsed_seconds=sum(c["elapsed_seconds"] for c in conditions.values()),
        error=manifest["error"],
    )


def evaluation_summary(evaluation_dir: Path) -> dict[str, Any] | None:
    """``summary.json`` of an evaluation; ``None`` until its manifest (written last) exists."""
    if not (evaluation_dir / MANIFEST).exists():
        return None
    return json.loads((evaluation_dir / SUMMARY).read_text(encoding="utf-8"))


def completed_main_runs(folders: StudyFolders) -> tuple[Path, ...]:
    """Run folders of completed main campaigns, by name; pilot runs stay out."""
    runs = folders.root / RUNS
    if not runs.is_dir():
        return ()
    return tuple(
        path
        for path in sorted(runs.iterdir())
        if path.is_dir() and (state := run_state(path)) is not None and state.evaluable
    )


def completed_evaluations(folders: StudyFolders) -> tuple[Path, ...]:
    """Evaluation folders of the study with their manifest (written last), by name."""
    return tuple(sorted(p.parent for p in (folders.root / EVALUATIONS).glob(f"*/{MANIFEST}")))


def _stage(directory: Path) -> ReferenceStage:
    summary = json.loads((directory / SUMMARY).read_text(encoding="utf-8"))
    return ReferenceStage(
        name=directory.name,
        sample_count=summary["sample_count"],
        mean=summary["mean"],
        relative_half_width=summary["relative_half_width"],
        precision_target_met=summary["precision_target_met"],
        summary_path=directory / SUMMARY,
    )


def _campaign_args(config: Path, output_dir: Path) -> list[str]:
    return [*CLI, "study-campaign", "--config", str(config), "--output-dir", str(output_dir)]


def _write_config(config: Mapping[str, Any], output_dir: Path) -> Path:
    """Input configuration next to the output folder; a used name is refused, never replaced."""
    output_dir.parent.mkdir(parents=True, exist_ok=True)
    return write_new_json(output_dir.with_name(output_dir.name + CONFIG_SUFFIX), config)


def _folder_name(name: str) -> str:
    if not name or name in {".", ".."} or Path(name).name != name:
        raise ValueError(f"Nome de pasta inválido: {name!r}. Use um nome simples, sem barra.")
    return name
