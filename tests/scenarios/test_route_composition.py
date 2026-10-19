from dataclasses import dataclass
from functools import partial

import pytest

from sandbox_aero.experiments.campaign_runner import CampaignConfig, run_campaign
from sandbox_aero.experiments.procedure_execution import Observation, SampleInput
from sandbox_aero.sampling.campaign_source import CampaignSource
from sandbox_aero.scenarios.route_execution import RoutePayload, execute_composed_route_sample
from sandbox_aero.scenarios.route_scenario import (
    RouteScenarioInput,
    run_composed_route_scenario,
    run_route_scenario,
)
from sandbox_aero.stopping.naive_fwci_procedure import NaiveFWCIConfig, NaiveFWCIProcedure


@pytest.mark.parametrize("seed", [101, 2026, 2027])
def test_default_composition_preserves_facade_and_draw_order(seed):
    scenario_input = RouteScenarioInput(seed=seed)
    assert run_composed_route_scenario(scenario_input) == run_route_scenario(scenario_input)


def test_substituting_noise_scales_fuel_without_changing_other_models():
    scenario_input = RouteScenarioInput(seed=2026)
    baseline = run_route_scenario(scenario_input)

    result = run_composed_route_scenario(scenario_input, noise_model=lambda rng: 2.0)

    assert result.wind_component_kt == baseline.wind_component_kt
    assert result.lift_drag_ratio == baseline.lift_drag_ratio
    assert result.base_fuel_consumed == baseline.base_fuel_consumed
    assert result.time_of_flight_hours == baseline.time_of_flight_hours
    assert result.noise_factor == 2.0
    assert result.fuel_consumed == pytest.approx(baseline.fuel_consumed * 2 / baseline.noise_factor)


def test_invalid_injected_model_output_is_rejected_at_scenario_boundary():
    with pytest.raises(ValueError, match="noise_factor"):
        run_composed_route_scenario(RouteScenarioInput(), noise_model=lambda rng: -1.0)


@dataclass(frozen=True)
class OscillatorPayload:
    amplitude: float
    gain: float


def test_same_runner_executes_composed_route_and_other_domain():
    count = 10
    route_source = CampaignSource(
        SampleInput(1, 2026, i, i, RoutePayload(25_000.0, 450.0)) for i in range(1, count + 1)
    )
    scalar_source = CampaignSource(
        SampleInput(1, 2026, i, i, OscillatorPayload(2.0, 3.0)) for i in range(1, count + 1)
    )
    route = partial(
        run_composed_route_scenario, wind_model=lambda rng: 0.0, noise_model=lambda rng: 1.0
    )
    route_executor = partial(execute_composed_route_sample, scenario=route)

    def oscillator_executor(sample):
        # Technical two-component control, not a validated physical scenario.
        displacement = sample.payload.amplitude
        response = displacement * sample.payload.gain
        return Observation(sample, response, displacement)

    results = []
    for name, inputs, executor in (
        ("route", route_source, route_executor),
        ("oscillator-control", scalar_source, oscillator_executor),
    ):
        results.append(
            run_campaign(
                CampaignConfig(1, 2026, name, "naive_fwci", count),
                source=inputs,
                executor=executor,
                procedure=NaiveFWCIProcedure(NaiveFWCIConfig(n_min=5, batch_size=5)),
            )
        )
    assert all(result.status == "completed" and result.cost == 5 for result in results)
    assert results[0].observations[0].diagnostics.wind_component_kt == 0.0
    assert results[1].outcome.estimate == pytest.approx(6.0)
    assert route_source.remaining == scalar_source.remaining == 5
