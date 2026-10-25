import ast
from pathlib import Path

PACKAGE = Path(__file__).parents[2] / "src" / "sandbox_aero"
STUDY_MAY_IMPORT = {
    "experiments",
    "stopping",
    "scenarios",
    "models",
    "sampling",
    "reporting",
    "study",
}


def imported_modules(path):
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.ImportFrom):
            yield node.module or ""
        elif isinstance(node, ast.Import):
            yield from (alias.name for alias in node.names)


def imported_subpackages(path):
    for name in imported_modules(path):
        parts = name.split(".")
        if parts[0] == "sandbox_aero" and len(parts) > 1:
            yield parts[1]


def forbidden_study_consumers(package):
    """Modules outside study/ that import it, other than the input adapters."""
    return {
        relative
        for path in package.rglob("*.py")
        if path.parent.name != "study" and "study" in set(imported_subpackages(path))
        for relative in [path.relative_to(package).as_posix()]
        if relative != "study_cli.py" and not relative.startswith("study_app/")
    }


def test_study_depends_only_on_allowed_layers_and_not_on_streamlit():
    for path in (PACKAGE / "study").glob("*.py"):
        assert set(imported_subpackages(path)) <= STUDY_MAY_IMPORT, path.name
        assert all(name.split(".")[0] != "streamlit" for name in imported_modules(path)), path.name


def test_only_the_cli_and_the_app_depend_on_study():
    assert "study" in set(imported_subpackages(PACKAGE / "study_cli.py"))
    assert forbidden_study_consumers(PACKAGE) == set()


def test_consumer_rule_accepts_the_app_and_rejects_other_modules(tmp_path):
    (tmp_path / "study_app").mkdir()
    (tmp_path / "study_app" / "profile_screen.py").write_text("from sandbox_aero.study import x\n")
    (tmp_path / "experiments").mkdir()
    (tmp_path / "experiments" / "runner.py").write_text("import sandbox_aero.study.config\n")
    assert forbidden_study_consumers(tmp_path) == {"experiments/runner.py"}


def test_only_the_process_adapter_and_the_output_writer_call_subprocess():
    callers = {
        path.relative_to(PACKAGE).as_posix()
        for path in PACKAGE.rglob("*.py")
        if "subprocess" in {name.split(".")[0] for name in imported_modules(path)}
    }
    assert callers == {"study/run_outputs.py", "study_app/jobs.py"}
    assert "study" not in set(imported_subpackages(PACKAGE / "study_app" / "jobs.py"))
