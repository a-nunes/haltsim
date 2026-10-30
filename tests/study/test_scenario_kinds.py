import json
from pathlib import Path

import numpy as np
import pytest
from scipy import stats

from sandbox_aero.sampling.plans import SamplingRange
from sandbox_aero.study.campaign_run import load_condition_records, start_study_run
from sandbox_aero.study.conditioned_route import StudyScenario
from sandbox_aero.study.config import load_study_config, parse_study_config
from sandbox_aero.study.engagement_adapter import EngagementScenario
from sandbox_aero.study.evaluation import evaluate_condition
from sandbox_aero.study.radar_adapter import RadarScenario
from sandbox_aero.study.reference import run_condition_reference
from sandbox_aero.study.streams import SeedStreams

MASTER_SEED = 20261030
CONFIG = Path(__file__).parents[1] / "fixtures" / "study-config-reduced.json"
SPEED = SamplingRange(350.0, 550.0)
ENGAGEMENT = EngagementScenario("engagement-test", SamplingRange(15_000.0, 40_000.0), SPEED, "mc")
RADAR = RadarScenario(
    "radar-test", SamplingRange(10_000.0, 35_000.0), SPEED, SamplingRange(1.0, 10.0), "mc"
)
RAW_SCENARIOS = {
    "engagement": {
        "kind": "engagement",
        "label": "engagement-test",
        "altitude_range_ft": [15_000.0, 40_000.0],
        "speed_range_kt": [350.0, 550.0],
        "sampling_method": "mc",
        "response": "first_miss_m",
    },
    "radar": {
        "kind": "radar",
        "label": "radar-test",
        "altitude_range_ft": [10_000.0, 35_000.0],
        "speed_range_kt": [350.0, 550.0],
        "rcs_range_m2": [1.0, 10.0],
        "sampling_method": "mc",
    },
}


def samples_of(scenario, count, prefix=(30, 10, 1)):
    return scenario.build_samples(
        condition=None,
        streams=SeedStreams(MASTER_SEED, prefix),
        count=count,
        campaign_id=1,
        campaign_seed=MASTER_SEED,
    )


def outputs_of(scenario, name, count=40_000):
    return np.array([scenario.execute(s).diagnostics[name] for s in samples_of(scenario, count)])


def raw_config(kind):
    raw = json.loads(CONFIG.read_text())
    raw["scenario"] = RAW_SCENARIOS[kind]
    raw["conditions"] = [
        {
            "name": "nominal",
            "index": 10,
            "n_max": 120,
            "model": {"kind": "nominal"},
            "reference": {"value": 18.45, "source": "test fixture", "summary_sha256": None},
        }
    ]
    return raw


def test_first_miss_keeps_the_shape_of_the_characterization():
    miss = outputs_of(ENGAGEMENT, "first_miss_m")
    assert miss.mean() == pytest.approx(18.45, rel=0.01)
    assert miss.std(ddof=1) / miss.mean() == pytest.approx(0.210, abs=0.005)
    assert stats.skew(miss) == pytest.approx(-0.15, abs=0.1)
    assert miss.max() <= 25.0


def test_time_to_kill_keeps_the_heavy_tail_and_gives_survivors_the_simulation_end():
    time_to_kill = outputs_of(ENGAGEMENT, "time_to_kill_s")
    killed = outputs_of(ENGAGEMENT, "target_killed").astype(bool)
    assert time_to_kill.mean() == pytest.approx(233.0, rel=0.02)
    assert time_to_kill.std(ddof=1) / time_to_kill.mean() == pytest.approx(0.275, abs=0.02)
    assert stats.skew(time_to_kill) == pytest.approx(5.47, abs=0.6)
    assert killed.mean() == pytest.approx(0.995, abs=0.002)
    assert (time_to_kill[~killed] == ENGAGEMENT.model.simulation_end_s).all()


def test_detection_range_keeps_the_shape_and_has_no_noise():
    detection = outputs_of(RADAR, "detection_range_nm")
    assert detection.mean() == pytest.approx(158.5, rel=0.01)
    assert detection.std(ddof=1) / detection.mean() == pytest.approx(0.116, abs=0.005)
    assert stats.skew(detection) == pytest.approx(-0.54, abs=0.15)
    sample = samples_of(RADAR, 1)[0]
    assert RADAR.execute(sample).response == RADAR.execute(sample).response


@pytest.mark.parametrize("scenario", [ENGAGEMENT, RADAR])
def test_values_depend_only_on_sample_id_not_on_requested_count(scenario):
    assert samples_of(scenario, 60) == samples_of(scenario, 145)[:60]


def test_both_engagement_responses_read_the_same_draws():
    other = EngagementScenario(
        "engagement-test",
        ENGAGEMENT.altitude_range,
        SPEED,
        "mc",
        response="time_to_kill_s",
    )
    samples = samples_of(ENGAGEMENT, 20)
    assert samples == samples_of(other, 20)
    first = ENGAGEMENT.execute(samples[0])
    assert other.execute(samples[0]).response == first.diagnostics["time_to_kill_s"]


@pytest.mark.parametrize(
    "kind,components",
    [
        ("engagement", {"inputs", "first_miss", "shot_outcome", "extra_time"}),
        ("radar", {"inputs"}),
    ],
)
def test_study_pipeline_runs_each_kind(tmp_path, kind, components):
    path = tmp_path / "config.json"
    path.write_text(json.dumps(raw_config(kind)))
    config = load_study_config(path)
    condition = config.condition("nominal")
    summary = run_condition_reference(
        config=config, condition=condition, output_dir=tmp_path / "reference", command="test"
    )
    assert summary["mean"] > 0
    run = tmp_path / "run"
    start_study_run(
        config_path=path,
        output_dir=run,
        conditions=None,
        methods=("fixed_budget", "chow_robbins"),
        command="test",
    )
    record = json.loads((run / "nominal" / "campaigns" / "0001" / "record.json").read_text())
    assert set(record["stream_keys"]) == components
    records = load_condition_records(run, "nominal", config.campaign_count)
    selected = config.select(conditions=None, methods=("fixed_budget", "chow_robbins"))
    evaluation = evaluate_condition(config=selected, condition=condition, records=records)
    costs = {m["name"]: m["cost"]["total"] for m in evaluation["methods"]}
    assert costs["fixed_budget"] == 120 * config.campaign_count


def test_route_is_the_default_kind():
    config = load_study_config(CONFIG)
    assert isinstance(config.scenario, StudyScenario)
    assert config.scenario.kind == "route"


@pytest.mark.parametrize("kind", ["engagement", "radar"])
def test_new_kinds_reject_adverse_conditions(kind):
    raw = raw_config(kind)
    raw["conditions"][0]["model"] = {"kind": "heavy_tail"}
    with pytest.raises(ValueError, match="only the nominal"):
        parse_study_config(raw)


def test_unknown_scenario_kind_is_rejected():
    raw = raw_config("radar")
    raw["scenario"] = {**raw["scenario"], "kind": "bomb"}
    with pytest.raises(ValueError, match="unknown scenario kind"):
        parse_study_config(raw)
