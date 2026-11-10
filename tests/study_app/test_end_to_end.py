"""The full methodology plan of the demonstration study, only through the interface."""

import time
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from sandbox_aero.study import protocol_freeze
from sandbox_aero.study.adequacy import RECOMMENDED_ACTION
from sandbox_aero.study_app import study_screen
from sandbox_aero.study_app.formatting import demoted_headings
from sandbox_aero.study_app.jobs import job_status

ROOT = Path(__file__).parents[2]
MAIN = ROOT / "src" / "sandbox_aero" / "study_app" / "main.py"


def by_label(widgets, label):
    return next(widget for widget in widgets if widget.label == label)


def texts(elements):
    return [element.value for element in elements]


def go(app, screen):
    app.sidebar.radio[0].set_value(screen).run()
    assert not app.exception
    assert app.session_state["screen"] == screen


def approve(app, gate):
    by_label(app.button, f"Conferir Gate {gate}").click().run()
    assert any(f"O Gate {gate} tem 0 pendências" in text for text in texts(app.success))
    by_label(app.text_input, "Nome de quem aprova").set_value("Teste")
    by_label(app.button, f"Aprovar Gate {gate}").click().run()
    assert not app.exception
    assert any(f"Gate {gate}: válida" in text for text in texts(app.success))


def finish(app, logs, job, timeout=180.0):
    """Wait for a process started by a screen, then run the page again from the files."""
    deadline = time.monotonic() + timeout
    while (status := job_status(logs, job)).running:
        assert time.monotonic() < deadline, status.log_tail
        time.sleep(0.2)
    assert status.exit_code == 0, status.log_tail
    app.run()
    assert not app.exception


def a5_states(markdown):
    """Candidate label -> A5 state code, from the condition tables of the A5."""
    states = {}
    for line in markdown.splitlines():
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) == 11 and cells[3].startswith("`"):
            states[cells[0]] = cells[3].strip("`")
    return states


@pytest.mark.slow
def test_demo_study_goes_from_t0_to_t7_with_one_a5_state_per_eligible_candidate(
    tmp_path, monkeypatch
):
    """Real reference, campaign and evaluation (about 30 s); run with `-m slow`."""

    def clean_tree():  # the freeze needs a clean Git tree (U22)
        return {"revision": "0123abc", "status_porcelain": "", "source_sha256": {}}

    monkeypatch.setattr(protocol_freeze, "code_provenance", clean_tree)
    monkeypatch.setattr(study_screen, "WORK_FOLDER", tmp_path / "estudos")
    folder = tmp_path / "estudos" / "estudo-demonstracao"
    logs = folder / "logs"
    app = AppTest.from_file(str(MAIN), default_timeout=60).run()

    # 1. Study screen: copy the demonstration study into a new work folder.
    by_label(app.button, "Copiar o estudo de demonstração").click().run()
    assert app.session_state["study_dir"] == str(folder)

    # 2. Gates 1 and 2: check and approve.
    go(app, "profile")
    approve(app, 1)
    go(app, "cards")
    approve(app, 2)
    go(app, "contract")

    # 3. T4: run the reference and use r; 4. approve Gate 3.
    go(app, "reference")
    by_label(app.button, "Rodar referência").click().run()
    finish(app, logs, "referencia-ref-1")
    by_label(app.button, "Usar este r").click().run()
    assert any("Todas as condições têm r" in text for text in texts(app.success))
    approve(app, 3)

    # 5. T5: freeze the A3.
    go(app, "freeze")
    app.checkbox[0].check().run()
    by_label(app.button, "Congelar").click().run()
    assert any("congelado em" in text for text in texts(app.success))

    # 6. Main campaign.
    go(app, "campaign")
    by_label(app.button, "Rodar campanha principal").click().run()
    finish(app, logs, "rodada-campanha-1")

    # 7. Results: evaluate the main campaign, then generate and read the A5.
    go(app, "results")
    by_label(app.button, "Rodar avaliação").click().run()
    finish(app, logs, "avaliacao-avaliacao-1")
    by_label(app.button, "Gerar registro (A4) e declaração (A5)").click().run()
    assert not app.exception
    a5 = (folder / "relatorios" / "avaliacao-1" / "a5.md").read_text(encoding="utf-8")
    states = a5_states(a5)
    assert set(states) == {"C03", "Naive", "AsaPy-inspired"}  # Fixed stays in the A4 only
    assert set(states.values()) <= set(RECOMMENDED_ACTION)
    # The A5 tab shows the file, its headings one level under the declaration (h2).
    assert demoted_headings(a5, 2).strip() in texts(app.markdown)
    assert any(text.startswith("Seleção condicional:") for text in texts(app.success))
