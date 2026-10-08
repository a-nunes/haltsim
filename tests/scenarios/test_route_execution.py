import pytest

from sandbox_aero.experiments.procedure_execution import Observation, SampleInput, ScenarioExecutor
from sandbox_aero.scenarios.route_execution import RoutePayload, execute_route_sample
from sandbox_aero.scenarios.route_scenario import RouteScenarioInput, run_route_scenario


def test_route_adapter_preserves_identity_seed_and_native_result():
    sample = SampleInput(
        campaign_id=2,
        campaign_seed=2027,
        sample_id=7,
        seed=101,
        payload=RoutePayload(altitude_ft=18_000.0, speed_kt=420.0, route_distance_nm=75.0),
    )
    expected = run_route_scenario(
        RouteScenarioInput(altitude_ft=18_000.0, speed_kt=420.0, route_distance_nm=75.0, seed=101)
    )

    observation = execute_route_sample(sample)

    assert observation.sample is sample
    assert observation.response == pytest.approx(expected.fuel_consumed)
    assert observation.diagnostics == expected


def test_executor_boundary_accepts_another_scalar_domain():
    sample = SampleInput(campaign_id=1, campaign_seed=0, sample_id=1, seed=0, payload=-2.0)

    def execute_scalar(sample: SampleInput[float]) -> Observation[float, str]:
        return Observation(sample=sample, response=sample.payload, diagnostics="control")

    executor: ScenarioExecutor[float, str] = execute_scalar
    observation = executor(sample)

    assert observation.sample is sample
    assert observation.response == -2.0
    assert observation.diagnostics == "control"


@pytest.mark.parametrize("response", [float("nan"), float("inf"), -float("inf")])
def test_observation_rejects_non_finite_response(response):
    sample = SampleInput(campaign_id=1, campaign_seed=0, sample_id=1, seed=0, payload=0.0)
    with pytest.raises(ValueError, match="finite"):
        Observation(sample=sample, response=response, diagnostics=None)


@pytest.mark.parametrize(
    "payload",
    [
        {"altitude_ft": 0.0, "speed_kt": 450.0},
        {"altitude_ft": 25_000.0, "speed_kt": -1.0},
        {"altitude_ft": 25_000.0, "speed_kt": 450.0, "route_distance_nm": float("nan")},
    ],
)
def test_route_payload_validates_domain_before_execution(payload):
    with pytest.raises(ValueError):
        RoutePayload(**payload)


@pytest.mark.parametrize(
    ("field", "value"),
    [("campaign_id", 0), ("sample_id", True), ("seed", -1), ("campaign_seed", 1.5)],
)
def test_sample_rejects_invalid_identity_or_seed(field, value):
    values = dict(campaign_id=1, campaign_seed=0, sample_id=1, seed=0, payload=0.0)
    values[field] = value
    with pytest.raises(ValueError, match=field):
        SampleInput(**values)
