"""Persist already-executed online results; never run scenarios or procedures."""

import csv
import hashlib
import json
from dataclasses import asdict, dataclass
from pathlib import Path

from sandbox_aero.experiments.campaign_runner import CampaignResult

FORMAT_VERSION = 1
EVALUATION_MODE_OPERATIONAL_STOP = "operational_stop"
EVALUATION_MODE_REPLAY = "replay"
COST_STATUS_BY_MODE = {
    EVALUATION_MODE_OPERATIONAL_STOP: "realized",
    EVALUATION_MODE_REPLAY: "virtual",
}


@dataclass(frozen=True)
class CampaignProvenance:
    source_id: str
    source_sha256: str
    code_revision: str
    scenario_version: str
    procedure_version: str
    procedure_config: dict[str, object]
    evaluation_mode: str = EVALUATION_MODE_OPERATIONAL_STOP

    def __post_init__(self) -> None:
        if self.evaluation_mode not in COST_STATUS_BY_MODE:
            raise ValueError(f"evaluation_mode must be one of {sorted(COST_STATUS_BY_MODE)}")
        for name in ("source_id", "code_revision", "scenario_version", "procedure_version"):
            if not isinstance(getattr(self, name), str) or not getattr(self, name).strip():
                raise ValueError(f"{name} must be nonempty")
        if len(self.source_sha256) != 64 or any(
            c not in "0123456789abcdef" for c in self.source_sha256
        ):
            raise ValueError("source_sha256 must be a lowercase SHA-256 digest")


def _json(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True)


def write_campaign_result(
    result: CampaignResult, output_dir: Path, *, provenance: CampaignProvenance
) -> Path:
    """Create a new result directory; incomplete writes retain an explicit marker.

    Payloads/diagnostics must be JSON-compatible values or dataclasses. Python
    JSON floats round-trip; unavailable native output remains null, never zero.
    """
    raw = []
    for observation in result.observations:
        row = asdict(observation)
        sample = row["sample"]
        raw.append(
            {
                "campaign_id": sample["campaign_id"],
                "campaign_seed": sample["campaign_seed"],
                "procedure_id": result.config.procedure_id,
                "sample_id": sample["sample_id"],
                "seed": sample["seed"],
                "response": observation.response,
                "payload_json": _json(sample["payload"]),
                "diagnostics_json": _json(row["diagnostics"]),
            }
        )
    outcome = _json(asdict(result.outcome) if result.outcome is not None else None)
    manifest = {
        "format_version": FORMAT_VERSION,
        "config": asdict(result.config),
        "provenance": asdict(provenance),
        "status": result.status,
        "cost": result.cost,
        "cost_status": COST_STATUS_BY_MODE[provenance.evaluation_mode],
        "attempted": result.attempted,
        "failed_attempts": result.failed_attempts,
        "error": result.error,
        "execution_complete": result.status != "failed",
    }
    _json(manifest)  # Validate before creating any files.
    output_dir.mkdir(parents=True, exist_ok=False)
    marker = output_dir / "INCOMPLETE"
    marker.write_text(
        "Result export is incomplete. Do not treat this directory as a complete package.\n"
    )
    with (output_dir / "observations.csv").open("x", newline="", encoding="utf-8") as stream:
        fields = (
            "campaign_id",
            "campaign_seed",
            "procedure_id",
            "sample_id",
            "seed",
            "response",
            "payload_json",
            "diagnostics_json",
        )
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(raw)
    (output_dir / "events.json").write_text(_json([asdict(e) for e in result.events]) + "\n")
    (output_dir / "outcome.json").write_text(outcome + "\n")
    manifest["artifacts"] = {
        name: hashlib.sha256((output_dir / name).read_bytes()).hexdigest()
        for name in ("observations.csv", "events.json", "outcome.json")
    }
    manifest["export_complete"] = True
    (output_dir / "manifest.json").write_text(_json(manifest) + "\n")
    marker.unlink()
    return output_dir


def load_campaign_result_files(path: Path) -> dict[str, object]:
    """Verify export completeness, version and artifact hashes before reading."""
    if (path / "INCOMPLETE").exists():
        raise ValueError("incomplete result export")
    manifest = json.loads((path / "manifest.json").read_text())
    if manifest.get("format_version") != FORMAT_VERSION or not manifest.get("export_complete"):
        raise ValueError("unsupported or incomplete result manifest")
    names = ("observations.csv", "events.json", "outcome.json")
    if set(manifest["artifacts"]) != set(names):
        raise ValueError("unexpected result artifacts")
    for name in names:
        if hashlib.sha256((path / name).read_bytes()).hexdigest() != manifest["artifacts"][name]:
            raise ValueError(f"artifact hash mismatch: {name}")
    with (path / "observations.csv").open(newline="", encoding="utf-8") as stream:
        observations = list(csv.DictReader(stream))
    return {
        "manifest": manifest,
        "observations": observations,
        "events": json.loads((path / "events.json").read_text()),
        "outcome": json.loads((path / "outcome.json").read_text()),
    }
