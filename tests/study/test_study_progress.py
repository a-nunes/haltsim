import json
from pathlib import Path

import pytest

from sandbox_aero.study.protocol_freeze import approve, frozen_version
from sandbox_aero.study.protocol_registry import load_registry
from sandbox_aero.study.protocol_runs import StudyFolders
from sandbox_aero.study.study_progress import (
    ATTENTION,
    CAMPAIGN,
    CONTRACT,
    DONE,
    FREEZE,
    PENDING,
    PROFILE,
    REFERENCE,
    WAITING,
    StepState,
    blocking_stage,
    cascade,
    cascaded_state,
    next_step,
    study_progress,
)

DEMO = Path(__file__).parents[2] / "examples" / "estudo-demonstracao.json"


@pytest.fixture
def registry():
    return load_registry(DEMO)


def states(registry, approvals, folders):
    return {step.step: step.state for step in study_progress(registry, approvals, folders)}


def write_run(folders, name, *, status):
    run = folders.run(name)
    run.mkdir(parents=True)
    manifest = {
        "status": status,
        "campaign_count": 200,
        "selection": {"methods": ["c03"]},
        "conditions": {"nominal": {"completed_campaigns": 200, "elapsed_seconds": 1.0}},
        "error": None,
    }
    (run / "manifest.json").write_text(json.dumps(manifest))


def test_a_new_demo_study_starts_at_the_profile_and_its_contract_waits_only_for_r(
    registry, tmp_path
):
    folders = StudyFolders(tmp_path)
    progress = study_progress(registry, {}, folders)
    found = {step.step: step.state for step in progress}
    assert found[PROFILE] == PENDING
    assert found[CONTRACT] == DONE  # the only pending item is the reference r (U01)
    assert found[REFERENCE] == PENDING
    assert next_step(progress).step == PROFILE
    assert [step.stage for step in progress] == [1, 2, 3, 4, 4, 4, 5]


def test_a_profile_changed_after_its_approval_needs_attention(registry, tmp_path):
    approvals = approve(registry, {}, 1, approver="Teste")
    changed = {**registry, "a1": {**registry["a1"], "estimand": "outro estimando"}}
    assert states(registry, approvals, StudyFolders(tmp_path))[PROFILE] == DONE
    assert states(changed, approvals, StudyFolders(tmp_path))[PROFILE] == ATTENTION


def test_freeze_is_done_only_for_the_current_contract_version(registry, tmp_path):
    folders = StudyFolders(tmp_path)
    frozen = folders.frozen("v1")
    frozen.mkdir(parents=True)
    (frozen / "manifest.json").write_text(
        json.dumps({"version": frozen_version(registry), "a3_sha256": "x"})
    )
    assert states(registry, {}, folders)[FREEZE] == DONE
    (frozen / "manifest.json").write_text(json.dumps({"version": "outra", "a3_sha256": "x"}))
    assert states(registry, {}, folders)[FREEZE] == ATTENTION


def test_only_a_completed_main_campaign_completes_the_campaign_step(registry, tmp_path):
    folders = StudyFolders(tmp_path)
    write_run(folders, "piloto-exploratorio-1", status="completed")
    write_run(folders, "campanha-1", status="running")
    assert states(registry, {}, folders)[CAMPAIGN] == PENDING
    write_run(folders, "campanha-2", status="completed")
    assert states(registry, {}, folders)[CAMPAIGN] == DONE


def test_the_cascade_shows_a_done_step_after_an_open_stage_as_waiting_for_it(registry, tmp_path):
    progress = study_progress(registry, {}, StudyFolders(tmp_path))
    assert blocking_stage(progress) == 1  # Gate 1 of the demonstration waits for approval
    shown = {step.step: step for step in cascade(progress)}
    assert shown[CONTRACT].state == WAITING and shown[CONTRACT].waits_for == 1
    assert shown[PROFILE].state == PENDING and shown[REFERENCE].state == PENDING
    # The cascade changes only what is shown: the core progress keeps the contract done.
    assert states(registry, {}, StudyFolders(tmp_path))[CONTRACT] == DONE


def test_the_cascade_keeps_every_state_when_no_earlier_stage_is_open():
    progress = (StepState(PROFILE, DONE), StepState(CONTRACT, ATTENTION), StepState(FREEZE, DONE))
    assert blocking_stage(progress) == 3
    assert [step.state for step in cascade(progress)] == [DONE, ATTENTION, WAITING]
    assert cascaded_state(DONE, 2, 3) == DONE and cascaded_state(DONE, 2, None) == DONE
