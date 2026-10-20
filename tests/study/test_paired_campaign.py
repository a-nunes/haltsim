import json
from dataclasses import replace
from pathlib import Path

import pytest

from sandbox_aero.study.config import MethodSpec, load_study_config
from sandbox_aero.study.paired_campaign import prepare_methods, run_paired_campaign

ROOT = Path(__file__).parents[1]
CONFIG = ROOT / "fixtures" / "study-config-reduced.json"
PILOT = Path(__file__).parent / "fixtures" / "pilot_v2_campaign_0001.json"


def test_nominal_adapter_with_pilot_prefix_reproduces_pilot_v2_campaign_1():
    expected = json.loads(PILOT.read_text())
    sts = MethodSpec(
        "sts_relative", "C02", "candidate", "relative", True, expected["sts_relative_parameters"]
    )
    config = load_study_config(CONFIG)
    config = replace(config, campaign_purpose=2, methods=(*config.methods, sts))
    nominal = replace(config.condition("nominal"), n_max=expected["n_max"])
    nominal = replace(nominal, reference=replace(nominal.reference, value=expected["reference"]))
    paired = run_paired_campaign(
        config=config,
        condition=nominal,
        methods=prepare_methods(config, nominal),
        campaign_id=1,
    )
    assert paired.streams.key(0) == (2, 0, 1, 0)
    for result in paired.results:
        want = expected["methods"][result.config.procedure_id]
        outcome = result.outcome
        got = {
            "status": result.status,
            "cost": result.cost,
            "sample_count": outcome.sample_count,
            "estimate": outcome.estimate,
            "interval": None if outcome.interval is None else list(outcome.interval),
            "stop_reason": outcome.stop_reason,
        }
        assert got == want, result.config.procedure_id


@pytest.mark.parametrize("condition_name", ["nominal", "heavy_tail", "dependence"])
def test_methods_see_identical_draws_per_sample_id_in_any_order(condition_name):
    config = load_study_config(CONFIG)
    condition = config.condition(condition_name)
    methods = prepare_methods(config, condition)
    forward = run_paired_campaign(
        config=config, condition=condition, methods=methods, campaign_id=2
    )
    backward = run_paired_campaign(
        config=config, condition=condition, methods=methods[::-1], campaign_id=2
    )
    seen = {}
    for result in forward.results + backward.results:
        assert result.cost >= 1
        for observation in result.observations:
            signature = (observation.sample, observation.response, observation.diagnostics)
            assert seen.setdefault(observation.sample.sample_id, signature) == signature
    by_method = {r.config.procedure_id: r for r in backward.results}
    for result in forward.results:
        other = by_method[result.config.procedure_id]
        assert (result.status, result.outcome) == (other.status, other.outcome)
    assert forward.samples == backward.samples
    assert forward.technical_failures == ()
