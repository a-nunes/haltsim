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


def test_slice_tracker_records_article_ready_outputs_slice_as_verified():
    row = row_for_slice("Article-ready outputs slice")
    next_review_note = row[7]

    assert row[0] == "7"
    assert row[2] == "implemented"
    assert row[3] == "Slices 1–6 implemented"
    assert row[4] == "`.compozy/tasks/article-ready-outputs-slice/_prd.md`"
    assert row[5] == "`.compozy/tasks/article-ready-outputs-slice/_techspec.md`"
    assert row[6] == "completed and verified"
    assert "sandbox-aero build-article-package" in next_review_note
    assert "outputs/article_ready/<run_id>/" in next_review_note
    assert "manifest.json" in next_review_note
    assert "crosswalk.csv" in next_review_note
    assert "three vector PDF figures" in next_review_note
    assert "task07_smoke_20260617" in next_review_note
    assert "28 passed" in next_review_note
    assert "651 passed" in next_review_note
    assert "All checks passed!" in next_review_note
    assert "55 files already formatted" in next_review_note
    assert "1098009 bytes" in next_review_note
    assert "post-change sync hit the same guardrail" in next_review_note


def test_slice_tracker_next_action_points_to_operational_cli_workflow_slice():
    tracker_text = read_slice_tracker()
    reference_row = row_for_slice("Empirical reference and comparison slice")
    article_row = row_for_slice("Article-ready outputs slice")
    operational_row = row_for_slice("Operational CLI and workflow slice")

    assert reference_row[0] == "6"
    assert reference_row[2] == "implemented"
    assert article_row[0] == "7"
    assert article_row[2] == "implemented"
    assert operational_row[0] == "8"
    assert operational_row[2] == "planned"
    assert operational_row[3] == "Slices 1–7 implemented"
    assert "Current next action" in tracker_text
    assert "Operational CLI and workflow slice" in tracker_text
    assert "sandbox-aero build-article-package" in tracker_text
    assert "local-only publication boundary" in tracker_text
    for forbidden_scope in (
        "Notion",
        "Overleaf",
        "GitHub release",
        "external storage",
        "ASA",
        "real AsaPy",
        "high-fidelity simulation",
    ):
        assert forbidden_scope in tracker_text
