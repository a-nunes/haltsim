import csv
from itertools import product
from pathlib import Path

import numpy as np
import pytest

from sandbox_aero.study.conditioned_route import (
    StudyScenario,
    build_samples,
    execute_conditioned_sample,
)
from sandbox_aero.study.conditions import NominalCondition
from sandbox_aero.study.day_factor_condition import DayFactorCondition
from sandbox_aero.study.heavy_tail_condition import HeavyTailCondition
from sandbox_aero.study.streams import SeedStreams, assert_distinct_streams

MASTER_SEED = 20261008
FIXTURES = Path(__file__).parent / "fixtures"
CONDITIONS = (NominalCondition(), HeavyTailCondition(), DayFactorCondition())


@pytest.mark.parametrize("index,condition", list(enumerate(CONDITIONS)))
def test_values_depend_only_on_sample_id_not_on_requested_count(index, condition):
    streams = SeedStreams(MASTER_SEED, (3, index, 7))

    def samples(count):
        return build_samples(
            scenario=StudyScenario(),
            condition=condition,
            streams=streams,
            count=count,
            campaign_id=7,
            campaign_seed=MASTER_SEED,
        )

    assert samples(60) == samples(300)[:60]
    assert samples(300) == samples(300)


def test_heavy_tail_event_frequency_and_event_wind():
    draws = HeavyTailCondition().draw(SeedStreams(MASTER_SEED, (900, 1)), 20_000)
    events = np.array([d["mixture_event"] for d in draws.diagnostics])
    wind = np.array(draws.wind_component_kt)
    base = np.array([d["base_wind_component_kt"] for d in draws.diagnostics])
    assert events.mean() == pytest.approx(0.05, abs=0.006)  # about 4 binomial SEs
    assert wind[events].mean() == pytest.approx(-200.0, abs=3.0)
    np.testing.assert_array_equal(wind[~events], base[~events])
    nominal = NominalCondition().draw(SeedStreams(MASTER_SEED, (900, 1)), 20_000)
    np.testing.assert_array_equal(base, nominal.wind_component_kt)


def test_day_factor_is_constant_in_blocks_with_mean_near_one():
    draws = DayFactorCondition().draw(SeedStreams(MASTER_SEED, (900, 2)), 25 * 2_000)
    blocks = np.array([d["day_block"] for d in draws.diagnostics])
    factors = np.array([d["day_factor"] for d in draws.diagnostics])
    np.testing.assert_array_equal(blocks, np.arange(50_000) // 25)
    per_block = factors.reshape(-1, 25)
    assert (per_block == per_block[:, :1]).all()
    assert per_block[:, 0].mean() == pytest.approx(1.0, abs=0.005)
    assert np.log(per_block[:, 0]).std(ddof=1) == pytest.approx(0.05, rel=0.05)
    base = np.array([d["base_noise_factor"] for d in draws.diagnostics])
    np.testing.assert_allclose(draws.noise_factor, base * factors, rtol=0, atol=0)


def test_stream_keys_are_distinct_across_conditions_campaigns_components_and_pilots():
    campaign_keys = [(3, c, k, j) for c, k, j in product(range(3), range(1, 51), range(5))]
    reference_keys = [(p, c, j) for p, c, j in product((0, 1), range(3), range(5))]
    pilot_keys = [(2, 0, k, j) for k, j in product(range(1, 51), range(3))]
    keys = campaign_keys + reference_keys + pilot_keys
    assert assert_distinct_streams(MASTER_SEED, keys) == len(keys)
    with pytest.raises(ValueError, match="duplicate"):
        assert_distinct_streams(MASTER_SEED, [(3, 0, 1, 0), (3, 0, 1, 0)])
    first = [SeedStreams(MASTER_SEED, (3, c, 1)).generator(0).random() for c in range(3)]
    assert len(set(first)) == 3


def test_nominal_adapter_reproduces_the_2026_10_08_preliminary_streams():
    with (FIXTURES / "nominal_preliminary_head.csv").open(newline="") as stream:
        expected = list(csv.DictReader(stream))
    samples = build_samples(
        scenario=StudyScenario(),
        condition=NominalCondition(),
        streams=SeedStreams(MASTER_SEED, (0, 0)),
        count=len(expected),
        campaign_id=1,
        campaign_seed=MASTER_SEED,
    )
    for sample, row in zip(samples, expected, strict=True):
        observation = execute_conditioned_sample(sample)
        assert sample.sample_id == int(row["sample_id"])
        assert sample.payload.altitude_ft == float(row["altitude_ft"])
        assert sample.payload.speed_kt == float(row["speed_kt"])
        for name, value in observation.diagnostics.items():
            assert value == float(row[name]), name
