import json
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from sandbox_aero.study.asa_replay import (
    load_round_results,
    replay_round,
    run_round_replay,
    summarize_round_reference,
)
from sandbox_aero.study.config import load_study_config, parse_study_config
from sandbox_aero.study.paired_campaign import (
    campaign_streams,
    method_record,
    prepare_methods,
    run_paired_campaign,
)

CONFIG = Path(__file__).parents[1] / "fixtures" / "study-config-reduced.json"
ENGAGEMENT_CONFIG = Path(__file__).parents[2] / "methodology/air-engagement"
METHODS = ("fixed_budget", "chow_robbins")


def route_config():
    return load_study_config(CONFIG).select(conditions=("nominal",), methods=METHODS)


def round_frame(config, condition, campaigns=2):
    """What the round executor writes, with the study responses in place of the ASA ones."""
    frames = []
    for campaign_id in range(1, campaigns + 1):
        samples = config.scenario.build_samples(
            condition=condition.model,
            streams=campaign_streams(config, condition, campaign_id),
            count=condition.n_max,
            campaign_id=campaign_id,
            campaign_seed=config.master_seed,
        )
        frame = pd.DataFrame([config.scenario.doe_columns(s.payload) for s in samples])
        frame["fuel_consumed"] = [config.scenario.execute(s).response for s in samples]
        frame["unit"] = campaign_id
        frames.append(frame)
    result = pd.concat(frames, ignore_index=True)
    result["experiment"] = np.arange(1, len(result) + 1)
    result["status"] = "ok"
    return result


def test_replay_matches_the_operational_stop_on_the_same_responses():
    config = route_config()
    condition = config.condition("nominal")
    records = replay_round(
        config=config, condition=condition, results=round_frame(config, condition)
    )
    methods = prepare_methods(config, condition)
    expected = [
        method_record(result)
        for campaign_id in (1, 2)
        for result in run_paired_campaign(
            config=config, condition=condition, methods=methods, campaign_id=campaign_id
        ).results
    ]
    assert records == expected


def test_a_rare_case_stays_out_of_the_sequence_and_counts_in_the_cost():
    config = route_config()
    condition = config.condition("nominal")
    results = round_frame(config, condition, campaigns=1)
    clean = replay_round(config=config, condition=condition, results=results)
    results.loc[2, "fuel_consumed"] = np.nan
    results.loc[2, "status"] = "no_detonation"
    records = {
        r.method: r for r in replay_round(config=config, condition=condition, results=results)
    }
    fixed = next(r for r in clean if r.method == "fixed_budget")
    assert records["fixed_budget"].cost == condition.n_max
    assert records["fixed_budget"].estimate != fixed.estimate
    values = results["fuel_consumed"].dropna()
    assert records["fixed_budget"].estimate == pytest.approx(values.mean())
    chow_robbins = next(r for r in clean if r.method == "chow_robbins")
    assert records["chow_robbins"].cost >= chow_robbins.cost


def test_time_to_kill_keeps_the_rows_that_have_no_first_miss():
    raw = json.loads((ENGAGEMENT_CONFIG / "a3-rodada-final-tempo-abate-config.json").read_text())
    raw["campaigns"]["count"] = 1
    raw["conditions"][0]["reference"] = {"value": 233.0, "source": "test", "summary_sha256": None}
    config = parse_study_config(raw).select(conditions=None, methods=METHODS)
    condition = config.condition("nominal")
    results = round_frame(config, condition, campaigns=1).rename(
        columns={"fuel_consumed": "target_tof_s"}
    )
    results["miss_first_m"] = 18.0
    results.loc[4, "miss_first_m"] = np.nan
    results.loc[4, "status"] = "no_shot"
    records = replay_round(config=config, condition=condition, results=results)
    fixed = next(r for r in records if r.method == "fixed_budget")
    assert fixed.estimate == pytest.approx(results["target_tof_s"].mean())


def test_replay_refuses_inputs_that_differ_from_the_study_samples():
    config = route_config()
    condition = config.condition("nominal")
    results = round_frame(config, condition, campaigns=1)
    results.loc[0, "altitude"] += 1.0
    with pytest.raises(ValueError, match="altitude differs"):
        replay_round(config=config, condition=condition, results=results)


def test_an_open_round_cannot_be_loaded(tmp_path):
    path = tmp_path / "results.csv.gz"
    pd.DataFrame({"experiment": [1, 2], "status": ["ok", "failed"]}).to_csv(path, index=False)
    with pytest.raises(ValueError, match="round not closed"):
        load_round_results(path)


def test_the_reference_of_the_asa_joins_rounds_and_rejects_repeated_rows():
    config = route_config()
    first = pd.DataFrame(
        {"experiment": [1, 2], "fuel_consumed": [100.0, 110.0], "status": ["ok", "ok"]}
    )
    second = pd.DataFrame(
        {"experiment": [3, 4], "fuel_consumed": [np.nan, 120.0], "status": ["no_shot", "ok"]}
    )
    summary = summarize_round_reference(config=config, results=[first, second])
    assert summary["mean"] == pytest.approx(110.0)
    assert (summary["sample_count"], summary["executions"]) == (3, 4)
    with pytest.raises(ValueError, match="repeat"):
        summarize_round_reference(config=config, results=[first, first])


def test_run_writes_the_evaluation_with_the_reference_of_the_asa_and_virtual_cost(tmp_path):
    config = route_config()
    condition = config.condition("nominal")
    results_path = tmp_path / "results.csv.gz"
    frame = round_frame(config, condition)
    frame.to_csv(results_path, index=False, compression="gzip")
    reference_path = tmp_path / "reference.json"
    reference_path.write_text(json.dumps({"mean": 1100.0}))
    bare = replace(config, excluded_methods=())
    evaluation = run_round_replay(
        config=bare,
        condition_name="nominal",
        results_path=results_path,
        reference_path=reference_path,
        output_dir=tmp_path / "evaluation",
        command="test",
    )
    condition_result = evaluation["conditions"][0]
    assert condition_result["reference"] == 1100.0
    assert evaluation["round"] == {"rows": len(frame), "statuses": {"ok": len(frame)}}
    assert {m["cost"]["cost_status"] for m in condition_result["methods"]} == {"virtual"}
    assert (tmp_path / "evaluation" / "summary.json").exists()
    records_text = (tmp_path / "evaluation" / "records.jsonl").read_text()
    lines = [json.loads(line) for line in records_text.splitlines()]
    assert [line["campaign_id"] for line in lines] == [1, 2]
    methods = {m["method"] for m in lines[0]["methods"]}
    assert methods == {m.name for m in bare.methods}
    fixed = next(m for m in lines[0]["methods"] if m["method"] == "fixed_budget")
    assert fixed["cost"] == condition.n_max and fixed["interval"] is None


def test_run_refuses_a_round_with_fewer_campaigns_than_the_protocol(tmp_path):
    config = route_config()
    results_path = tmp_path / "results.csv.gz"
    frame = round_frame(config, config.condition("nominal"), campaigns=1)
    frame.to_csv(results_path, index=False, compression="gzip")
    reference_path = tmp_path / "reference.json"
    reference_path.write_text(json.dumps({"mean": 1100.0}))
    with pytest.raises(ValueError, match="must have 2 campaigns"):
        run_round_replay(
            config=config,
            condition_name="nominal",
            results_path=results_path,
            reference_path=reference_path,
            output_dir=tmp_path / "evaluation",
            command="test",
        )
