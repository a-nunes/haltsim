import importlib
import sys

EXPECTED_PUBLIC_API = (
    "aerodynamics",
    "atmosphere",
    "route_fuel",
    "stochastic",
)
FOCUSED_MODEL_MODULES = tuple(
    f"sandbox_aero.models.{module_name}" for module_name in EXPECTED_PUBLIC_API
)
EXPECTED_EXISTING_PUBLIC_IMPORTS = {
    "sandbox_aero.scenarios": (
        "RouteScenarioInput",
        "RouteScenarioResult",
        "run_route_scenario",
    ),
    "sandbox_aero.sampling": (
        "SamplingPlanConfig",
        "SamplingRange",
        "generate_sampling_plan",
    ),
    "sandbox_aero.stopping": (
        "StoppingConfig",
        "StoppingDecision",
        "evaluate_stopping_checkpoint",
    ),
    "sandbox_aero.experiments": (
        "BatchExecutionConfig",
        "BatchExecutionEvidence",
        "build_stopping_comparison",
        "execute_sampling_plan_in_batches",
    ),
    "sandbox_aero.cli": (
        "build_parser",
        "main",
    ),
}
EXPECTED_MODULE_PUBLIC_API = {
    "sandbox_aero.models.aerodynamics": (
        "DEFAULT_REFERENCE_ALTITUDE_FT",
        "DEFAULT_REFERENCE_SPEED_KT",
        "DragPolarConfig",
        "calculate_drag_coefficient",
        "calculate_lift_coefficient",
        "calculate_lift_coefficient_from_density_ratio",
        "calculate_lift_drag_ratio",
        "calculate_lift_drag_ratio_from_coefficients",
    ),
    "sandbox_aero.models.atmosphere": (
        "DEFAULT_DENSITY_SCALE_HEIGHT_FT",
        "calculate_density_ratio",
    ),
    "sandbox_aero.models.route_fuel": (
        "DEFAULT_SYNTHETIC_THRUST_SPECIFIC_FACTOR",
        "RouteFuelConfig",
        "RouteFuelResult",
        "calculate_base_fuel_consumed",
        "calculate_ground_speed_kt",
        "calculate_route_fuel",
        "calculate_wind_factor",
    ),
    "sandbox_aero.models.stochastic": (
        "ResidualNoiseConfig",
        "WindModelConfig",
        "calculate_lognormal_noise_factor",
        "sample_wind_component_kt",
    ),
}


def clear_model_modules() -> None:
    for module_name in ("sandbox_aero.models", *FOCUSED_MODEL_MODULES):
        sys.modules.pop(module_name, None)


def test_models_package_imports_without_cli_or_experiment_side_effects(
    capsys,
    tmp_path,
    monkeypatch,
):
    monkeypatch.chdir(tmp_path)
    clear_model_modules()
    sys.modules.pop("sandbox_aero.cli", None)
    sys.modules.pop("sandbox_aero.experiments", None)

    models_package = importlib.import_module("sandbox_aero.models")
    captured = capsys.readouterr()

    assert models_package.__all__ == EXPECTED_PUBLIC_API
    assert "sandbox_aero.cli" not in sys.modules
    assert "sandbox_aero.experiments" not in sys.modules
    assert captured.out == ""
    assert captured.err == ""
    assert list(tmp_path.iterdir()) == []


def test_focused_model_modules_import_without_filesystem_writes(capsys, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    clear_model_modules()

    imported_modules = [
        importlib.import_module(module_name) for module_name in FOCUSED_MODEL_MODULES
    ]
    captured = capsys.readouterr()

    assert [module.__name__ for module in imported_modules] == list(FOCUSED_MODEL_MODULES)
    assert {
        module.__name__: module.__all__ for module in imported_modules
    } == EXPECTED_MODULE_PUBLIC_API
    assert captured.out == ""
    assert captured.err == ""
    assert list(tmp_path.iterdir()) == []


def test_models_all_exposes_only_focused_skeleton_modules():
    models_package = importlib.import_module("sandbox_aero.models")

    assert models_package.__all__ == EXPECTED_PUBLIC_API
    assert all(not symbol.startswith("_") for symbol in models_package.__all__)
    assert "WindModelConfig" not in models_package.__all__
    assert "RouteFuelResult" not in models_package.__all__
    assert "calculate_lift_drag_ratio" not in models_package.__all__


def test_reexported_model_modules_match_internal_modules():
    models_package = importlib.import_module("sandbox_aero.models")

    for public_name in EXPECTED_PUBLIC_API:
        module = importlib.import_module(f"sandbox_aero.models.{public_name}")
        assert getattr(models_package, public_name) is module


def test_existing_public_imports_remain_stable_after_models_package_is_added(
    capsys,
    tmp_path,
    monkeypatch,
):
    monkeypatch.chdir(tmp_path)
    importlib.import_module("sandbox_aero.models")

    imported_packages = {
        package_name: importlib.import_module(package_name)
        for package_name in EXPECTED_EXISTING_PUBLIC_IMPORTS
    }
    captured = capsys.readouterr()

    for package_name, public_symbols in EXPECTED_EXISTING_PUBLIC_IMPORTS.items():
        package = imported_packages[package_name]
        for public_symbol in public_symbols:
            assert hasattr(package, public_symbol), f"{package_name} missing {public_symbol}"
    assert captured.out == ""
    assert captured.err == ""
    assert list(tmp_path.iterdir()) == []
