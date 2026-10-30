"""Synthetic air-engagement model, calibrated by shape on the ASA characterization runs.

The constants are frozen from ``asa/tools/calibrate_shapes.py`` over the 1,000 runs of
``outputs/asa-char-20261029``. The caller owns the streams: each random component enters
as one uniform draw in [0, 1). This reproduces the shape of the outputs; it is not an
air-combat model.
"""

from dataclasses import dataclass

ALTITUDE_CENTER_FT = 27_500.0
ALTITUDE_SCALE_FT = 12_500.0
SPEED_CENTER_KT = 450.0
SPEED_SCALE_KT = 100.0


@dataclass(frozen=True)
class ShotOutcome:
    """One way an engagement ends: shots fired and whether the target was killed."""

    shots: int
    target_killed: bool
    probability: float


@dataclass(frozen=True)
class EngagementModelConfig:
    """Normalized inputs: altitude and speed are centered and scaled to about [-1, 1]."""

    miss_upper_m: float = 25.0
    miss_floor_m: float = 11.894
    miss_floor_altitude_slope_m: float = -2.110
    miss_floor_speed_slope_m: float = -1.017
    first_kill_time_s: float = 216.574
    first_kill_time_altitude_slope_s: float = -13.467
    first_kill_time_speed_slope_s: float = -21.734
    extra_time_per_shot_lower_s: float = 34.0
    extra_time_per_shot_upper_s: float = 217.6
    simulation_end_s: float = 839.9
    shot_outcomes: tuple[ShotOutcome, ...] = (
        ShotOutcome(1, True, 0.900),
        ShotOutcome(2, True, 0.082),
        ShotOutcome(2, False, 0.003),
        ShotOutcome(3, True, 0.013),
        ShotOutcome(3, False, 0.002),
    )


def calculate_first_miss_m(
    altitude_ft: float, speed_kt: float, draw: float, config: EngagementModelConfig
) -> float:
    """Uniform between a floor that falls with altitude and speed and the fixed upper bound."""
    altitude, speed = _normalized(altitude_ft, speed_kt)
    floor = (
        config.miss_floor_m
        + config.miss_floor_altitude_slope_m * altitude
        + config.miss_floor_speed_slope_m * speed
    )
    return floor + draw * (config.miss_upper_m - floor)


def select_shot_outcome(draw: float, config: EngagementModelConfig) -> ShotOutcome:
    """The characterization shows no effect of the inputs on the outcome: fixed probabilities."""
    cumulative = 0.0
    for outcome in config.shot_outcomes:
        cumulative += outcome.probability
        if draw < cumulative:
            return outcome
    return config.shot_outcomes[-1]


def calculate_time_to_kill_s(
    altitude_ft: float,
    speed_kt: float,
    outcome: ShotOutcome,
    draw: float,
    config: EngagementModelConfig,
) -> float:
    """A surviving target gets the simulation end (decision of 2026-10-30, item 9)."""
    if not outcome.target_killed:
        return config.simulation_end_s
    altitude, speed = _normalized(altitude_ft, speed_kt)
    first_kill_time = (
        config.first_kill_time_s
        + config.first_kill_time_altitude_slope_s * altitude
        + config.first_kill_time_speed_slope_s * speed
    )
    lower, upper = config.extra_time_per_shot_lower_s, config.extra_time_per_shot_upper_s
    return first_kill_time + (outcome.shots - 1) * (lower + draw * (upper - lower))


def _normalized(altitude_ft: float, speed_kt: float) -> tuple[float, float]:
    return (
        (altitude_ft - ALTITUDE_CENTER_FT) / ALTITUDE_SCALE_FT,
        (speed_kt - SPEED_CENTER_KT) / SPEED_SCALE_KT,
    )
