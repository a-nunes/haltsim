import csv
import json
from math import ceil
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pytest

from sandbox_aero.study.config import load_study_config
from sandbox_aero.study.reference import run_condition_reference, summarize_reference
from sandbox_aero.study.run_outputs import sha256_file

CONFIG = Path(__file__).parents[1] / "fixtures" / "study-config-reduced.json"


def read_ids(path):
    with path.open(newline="") as stream:
        return [int(row["sample_id"]) for row in csv.DictReader(stream)]


def test_summary_follows_the_nominal_reference_formulas():
    values = [100.0, 110.0, 90.0, 105.0]
    summary = summarize_reference(values, confidence_level=0.99, relative_target=0.001)
    z = NormalDist().inv_cdf(0.995)
    s = np.std(values, ddof=1)
    assert summary["half_width"] == pytest.approx(z * s / 2)
    assert summary["planned_reference_size_approximation"] == ceil((z * s / (0.001 * 101.25)) ** 2)
    assert summary["precision_target_met"] is False


def test_reference_stages_size_the_final_run_and_extend_the_same_streams(tmp_path):
    config = load_study_config(CONFIG)
    nominal = config.condition("nominal")
    final = run_condition_reference(
        config=config, condition=nominal, output_dir=tmp_path / "nominal", command="test"
    )
    root = tmp_path / "nominal"
    stages = {p.name: json.loads((p / "summary.json").read_text()) for p in root.iterdir()}
    extensions = sorted(name for name in stages if name.startswith("extension-"))
    assert extensions  # the final stage misses the target in this seed
    assert set(stages) == {"preliminary", "final", *extensions}
    planned_final = stages["preliminary"]["planned_reference_size_approximation"]
    assert read_ids(root / "final" / "observations.csv") == list(range(1, planned_final + 1))
    previous = stages["final"]
    for name in extensions:
        extra = read_ids(root / name / "additional_observations.csv")
        planned = previous["planned_reference_size_approximation"]
        assert extra == list(range(previous["sample_count"] + 1, planned + 1))
        previous = stages[name]
    assert final == previous
    assert final["precision_target_met"] is True
    for stage in stages:
        manifest = json.loads((root / stage / "manifest.json").read_text())
        for name, digest in manifest["artifacts"].items():
            assert sha256_file(root / stage / name) == digest
    preliminary_keys = json.loads((root / "preliminary" / "manifest.json").read_text())
    final_keys = json.loads((root / "final" / "manifest.json").read_text())
    assert preliminary_keys["stream_keys"]["wind"] == [900, 0, 1]
    assert final_keys["stream_keys"]["wind"] == [901, 0, 1]
    with pytest.raises(FileExistsError):
        run_condition_reference(config=config, condition=nominal, output_dir=root, command="x")
