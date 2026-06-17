from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SLICE_TRACKER_PATH = (
    REPO_ROOT / ".compozy" / "tasks" / "incremental-prd-slicing" / "slice-tracker.md"
)
SCENARIO_TECHSPEC_PATH = ".compozy/tasks/scenario-model-hardening-slice/_techspec.md"
CANONICAL_PRD_PATH = ".compozy/specs/prd-sandbox-minimo.md"
CANONICAL_SPEC_PATH = ".compozy/specs/sige-2026-sandbox-especificacao.md"
MODEL_DIAGNOSTIC_FIELDS = (
    "wind_component_kt",
    "noise_factor",
    "base_fuel_consumed",
    "ground_speed_kt",
    "lift_drag_ratio",
)


def read_slice_tracker() -> str:
    return SLICE_TRACKER_PATH.read_text(encoding="utf-8")


def tracker_rows() -> list[list[str]]:
    rows = []
    for line in read_slice_tracker().splitlines():
        stripped_line = line.strip()
        if not stripped_line.startswith("|"):
            continue
        if stripped_line.startswith("|---") or "| Order |" in stripped_line:
            continue
        rows.append([cell.strip() for cell in stripped_line.strip("|").split("|")])
    return rows


def row_for_slice(slice_name: str) -> list[str]:
    matches = [row for row in tracker_rows() if len(row) > 1 and row[1] == slice_name]
    assert len(matches) == 1
    return matches[0]


def test_slice_tracker_records_scenario_model_hardening_slice_and_techspec_path():
    row = row_for_slice("Scenario Model Hardening Slice")

    assert row[0] == "5"
    assert row[2] == "implemented"
    assert row[3] == "Slices 1–4 implemented"
    assert row[5] == f"`{SCENARIO_TECHSPEC_PATH}`"
    assert row[6] == "completed and verified"


def test_slice_tracker_records_canonical_prd_context_without_formal_slice_prd():
    row = row_for_slice("Scenario Model Hardening Slice")
    prd_context = row[4]

    assert "No formal slice `_prd.md`" in prd_context
    assert CANONICAL_PRD_PATH in prd_context
    assert CANONICAL_SPEC_PATH in prd_context
    assert "scenario-model-hardening-slice/_prd.md" not in prd_context


def test_slice_tracker_next_action_uses_hardened_model_evidence_before_reference_work():
    tracker_text = read_slice_tracker()
    hardening_row = row_for_slice("Scenario Model Hardening Slice")
    reference_row = row_for_slice("Empirical reference and comparison slice")

    assert hardening_row[0] == "5"
    assert reference_row[0] == "6"
    assert reference_row[3] == "Slices 1–5 implemented"
    assert "qa/verification-report.md" in tracker_text
    assert "synthetic-route-model-v1" in tracker_text
    assert "hardened synthetic route model" in tracker_text
    for diagnostic_field in MODEL_DIAGNOSTIC_FIELDS:
        assert diagnostic_field in tracker_text
