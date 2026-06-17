import importlib
import sys
from math import exp, isfinite

import numpy as np
import pytest

from sandbox_aero.models.stochastic import (
    ResidualNoiseConfig,
    WindModelConfig,
    calculate_lognormal_noise_factor,
    sample_wind_component_kt,
)


def test_same_seed_reproduces_wind_and_noise_sequence():
    first_rng = np.random.default_rng(2026)
    second_rng = np.random.default_rng(2026)

    first_sequence = [
        sample_wind_component_kt(first_rng),
        calculate_lognormal_noise_factor(first_rng),
        sample_wind_component_kt(first_rng),
        calculate_lognormal_noise_factor(first_rng),
    ]
    second_sequence = [
        sample_wind_component_kt(second_rng),
        calculate_lognormal_noise_factor(second_rng),
        sample_wind_component_kt(second_rng),
        calculate_lognormal_noise_factor(second_rng),
    ]

    assert first_sequence == second_sequence


def test_default_wind_sample_is_finite_float():
    rng = np.random.default_rng(2026)

    wind_component_kt = sample_wind_component_kt(rng)

    assert isinstance(wind_component_kt, float)
    assert isfinite(wind_component_kt)


def test_default_noise_factor_is_finite_positive_float():
    rng = np.random.default_rng(2026)

    noise_factor = calculate_lognormal_noise_factor(rng)

    assert isinstance(noise_factor, float)
    assert isfinite(noise_factor)
    assert noise_factor > 0.0


@pytest.mark.parametrize(
    "standard_deviation_wind_component_kt",
    [-1.0, float("inf"), float("nan")],
)
def test_invalid_wind_standard_deviation_is_rejected(
    standard_deviation_wind_component_kt,
):
    with pytest.raises(ValueError, match="standard_deviation_wind_component_kt"):
        WindModelConfig(
            standard_deviation_wind_component_kt=standard_deviation_wind_component_kt,
        )


@pytest.mark.parametrize("sigma_noise", [0.0, -0.01, float("inf"), float("nan")])
def test_non_positive_or_non_finite_noise_sigma_is_rejected(sigma_noise):
    with pytest.raises(ValueError, match="sigma_noise"):
        ResidualNoiseConfig(sigma_noise=sigma_noise)


def test_configurable_noise_sigma_changes_sampled_factor_without_api_change():
    seed = 2026
    low_sigma_rng = np.random.default_rng(seed)
    high_sigma_rng = np.random.default_rng(seed)

    low_sigma_factor = calculate_lognormal_noise_factor(
        low_sigma_rng,
        ResidualNoiseConfig(sigma_noise=0.01),
    )
    high_sigma_factor = calculate_lognormal_noise_factor(
        high_sigma_rng,
        ResidualNoiseConfig(sigma_noise=0.08),
    )

    assert low_sigma_factor != high_sigma_factor
    assert low_sigma_factor > 0.0
    assert high_sigma_factor > 0.0


def test_lognormal_noise_factor_uses_centered_formula():
    sigma_noise = 0.03
    rng = np.random.default_rng(2026)
    expected_rng = np.random.default_rng(2026)
    epsilon = float(expected_rng.normal(loc=0.0, scale=sigma_noise))

    noise_factor = calculate_lognormal_noise_factor(
        rng,
        ResidualNoiseConfig(sigma_noise=sigma_noise),
    )

    assert noise_factor == pytest.approx(exp(epsilon - 0.5 * sigma_noise**2))


def test_stochastic_import_has_no_stdout_stderr_or_filesystem_writes(
    capsys,
    tmp_path,
    monkeypatch,
):
    monkeypatch.chdir(tmp_path)
    sys.modules.pop("sandbox_aero.models.stochastic", None)

    module = importlib.import_module("sandbox_aero.models.stochastic")
    captured = capsys.readouterr()

    assert module.__all__ == (
        "ResidualNoiseConfig",
        "WindModelConfig",
        "calculate_lognormal_noise_factor",
        "sample_wind_component_kt",
    )
    assert captured.out == ""
    assert captured.err == ""
    assert list(tmp_path.iterdir()) == []
