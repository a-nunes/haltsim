import pytest

from sandbox_aero.study_app import study_overview


@pytest.fixture(autouse=True)
def work(tmp_path, monkeypatch):
    """Work folder of the app inside ``tmp_path``: the app writes its recent-study record
    there, never in ``outputs/``."""
    folder = tmp_path / "estudos"
    monkeypatch.setattr(study_overview, "WORK_FOLDER", folder)
    return folder
