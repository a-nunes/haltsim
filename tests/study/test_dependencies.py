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


def imported_subpackages(path):
    for node in ast.walk(ast.parse(path.read_text())):
        names = [node.module or ""] if isinstance(node, ast.ImportFrom) else []
        names += [alias.name for alias in node.names] if isinstance(node, ast.Import) else []
        for name in names:
            parts = name.split(".")
            if parts[0] == "sandbox_aero" and len(parts) > 1:
                yield parts[1]


def test_study_depends_only_on_allowed_layers_and_only_the_cli_depends_on_study():
    for path in (PACKAGE / "study").glob("*.py"):
        assert set(imported_subpackages(path)) <= STUDY_MAY_IMPORT, path.name
    users = {
        path.relative_to(PACKAGE).as_posix()
        for path in PACKAGE.rglob("*.py")
        if "study" in set(imported_subpackages(path)) and path.parent.name != "study"
    }
    assert users == {"study_cli.py"}
