import importlib
import sys

import sandbox_aero.sampling.plans as plans
from sandbox_aero.sampling import SamplingPlanConfig, SamplingRange, generate_sampling_plan

EXPECTED_PUBLIC_API = (
    "SamplingPlanConfig",
    "SamplingRange",
    "generate_sampling_plan",
)


def test_public_sampling_imports_succeed():
    assert SamplingRange is plans.SamplingRange
    assert SamplingPlanConfig is plans.SamplingPlanConfig
    assert generate_sampling_plan is plans.generate_sampling_plan


def test_sampling_all_contains_only_public_contracts():
    sampling_package = importlib.import_module("sandbox_aero.sampling")

    assert sampling_package.__all__ == EXPECTED_PUBLIC_API


def test_reexported_symbols_match_internal_definitions():
    sampling_package = importlib.import_module("sandbox_aero.sampling")

    assert sampling_package.SamplingRange is plans.SamplingRange
    assert sampling_package.SamplingPlanConfig is plans.SamplingPlanConfig
    assert sampling_package.generate_sampling_plan is plans.generate_sampling_plan


def test_importing_sampling_package_is_side_effect_free(capsys, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    sys.modules.pop("sandbox_aero.sampling", None)
    sys.modules.pop("sandbox_aero.sampling.plans", None)

    sampling_package = importlib.import_module("sandbox_aero.sampling")
    captured = capsys.readouterr()

    assert sampling_package.__all__ == EXPECTED_PUBLIC_API
    assert captured.out == ""
    assert captured.err == ""
    assert list(tmp_path.iterdir()) == []
