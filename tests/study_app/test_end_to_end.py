"""The full methodology plan of the demonstration study, only through the interface."""

import time
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from sandbox_aero.study import protocol_freeze
from sandbox_aero.study.adequacy import RECOMMENDED_ACTION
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
    assert app.main.title[0].value == screen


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
    folder = tmp_path / "estudos" / "demonstracao"
    logs = folder / "logs"
    app = AppTest.from_file(str(MAIN), default_timeout=60).run()

    # 1. T0: copy the example into a new work folder.
    by_label(app.text_input, "Pasta de trabalho nova").set_value(str(folder))
    by_label(app.button, "Copiar exemplo").click().run()
    assert app.session_state["study_dir"] == str(folder)

    # 2. Gates 1 and 2: check and approve.
    go(app, "T1 Perfil")
    approve(app, 1)
    go(app, "T2 Cartões")
    approve(app, 2)
    go(app, "T3 Contrato")

    # 3. T4: run the reference and use r; 4. approve Gate 3.
    go(app, "T4 Referência e Gate 3")
    by_label(app.button, "Rodar referência").click().run()
    finish(app, logs, "referencia-ref-1")
    by_label(app.button, "Usar este r").click().run()
    assert any("Todas as condições têm r" in text for text in texts(app.success))
    approve(app, 3)

    # 5. T5: freeze the A3.
    go(app, "T5 Congelamento")
    by_label(app.button, "Congelar").click().run()
    assert any("congelado em" in text for text in texts(app.success))

    # 6. T6: main campaign, then its evaluation.
    go(app, "T6 Execução")
    by_label(app.button, "Rodar campanha principal").click().run()
    finish(app, logs, "rodada-campanha-1")
    by_label(app.button, "Rodar avaliação").click().run()
    finish(app, logs, "avaliacao-avaliacao-1")

    # 7. T7: generate and read the A5.
    go(app, "T7 Resultados")
    by_label(app.button, "Gerar A4 e A5").click().run()
    assert not app.exception
    a5 = (folder / "relatorios" / "avaliacao-1" / "a5.md").read_text(encoding="utf-8")
    states = a5_states(a5)
    assert set(states) == {"C03", "Naive", "AsaPy-inspired"}  # Fixed stays in the A4 only
    assert set(states.values()) <= set(RECOMMENDED_ACTION)
    assert a5.strip() in texts(app.markdown)  # the A5 tab shows the file
