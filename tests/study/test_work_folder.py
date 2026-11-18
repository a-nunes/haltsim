import os
from pathlib import Path

from sandbox_aero.study.protocol_registry import REGISTRY_FILE, create_study, new_registry
from sandbox_aero.study.work_folder import (
    NAME_EMPTY,
    NAME_TAKEN,
    NAME_UNSAFE,
    RECENT_FILE,
    RecentStudy,
    examples_in,
    most_recent_study,
    recent_study,
    record_recent,
    study_name_problem,
)

EXAMPLES = Path(__file__).parents[2] / "examples"


def set_time(folder, seconds):
    for path in (folder, folder / REGISTRY_FILE):
        os.utime(path, (seconds, seconds))


def test_the_most_recent_study_is_the_readable_one_changed_last(tmp_path):
    for name, seconds in (("alfa", 1_000), ("beta", 3_000), ("gama", 2_000)):
        create_study(new_registry(), tmp_path / name)
        set_time(tmp_path / name, seconds)
    assert most_recent_study(tmp_path) == tmp_path / "beta"
    (tmp_path / "beta" / REGISTRY_FILE).write_text("{", encoding="utf-8")  # damaged
    set_time(tmp_path / "beta", 3_000)
    assert most_recent_study(tmp_path) == tmp_path / "gama"
    assert most_recent_study(tmp_path / "nenhuma") is None


def test_the_recent_record_keeps_the_study_and_the_place(tmp_path):
    work = tmp_path / "estudos"
    create_study(new_registry(), work / "alfa")
    record_recent(work, work / "alfa", "cards.parameters")
    assert recent_study(work) == RecentStudy(work / "alfa", "cards.parameters")
    assert {path.name for path in work.iterdir()} == {"alfa", RECENT_FILE}  # no study touched


def test_a_missing_damaged_or_stale_recent_record_is_no_record(tmp_path):
    assert recent_study(tmp_path) is None  # missing
    (tmp_path / RECENT_FILE).write_text("{não é json", encoding="utf-8")
    assert recent_study(tmp_path) is None  # damaged
    (tmp_path / RECENT_FILE).write_text('["alfa"]', encoding="utf-8")
    assert recent_study(tmp_path) is None  # wrong shape
    record_recent(tmp_path, tmp_path / "apagado", "profile.decision")
    assert recent_study(tmp_path) is None  # the study folder is gone


def test_a_new_study_name_must_be_filled_safe_and_free(tmp_path):
    create_study(new_registry(), tmp_path / "alfa")
    assert study_name_problem(tmp_path, "  ") == NAME_EMPTY
    for name in ("../fora", "com espaço", ".oculto", "acentuação", "a/b", "x" * 81):
        assert study_name_problem(tmp_path, name) == NAME_UNSAFE, name
    assert study_name_problem(tmp_path, "alfa") == NAME_TAKEN
    assert study_name_problem(tmp_path, "estudo_2-b") is None


def test_examples_are_the_registry_files_that_load(tmp_path):
    (tmp_path / "quebrado.json").write_text("{", encoding="utf-8")
    (tmp_path / "notas.txt").write_text("x", encoding="utf-8")
    create_study(new_registry(), tmp_path / "pasta")  # a folder is not an example
    assert examples_in(tmp_path) == ()
    names = [path.name for path in examples_in(EXAMPLES)]
    assert {"estudo-demonstracao.json", "estudo-cenario-01.json"} <= set(names)
