"""Synthetic radar-detection model, calibrated by shape on the ASA characterization runs.

The constants are frozen from ``asa/tools/calibrate_shapes.py`` over the 1,000 runs of
``outputs/asa-char-20261029``. The model has no noise, like the ASA ground radar, where the
seed does not change the output. Speed has no measurable effect on the detection range.
"""

from dataclasses import dataclass
from math import exp, log

ALTITUDE_UNIT_FT = 10_000.0


@dataclass(frozen=True)
class RadarModelConfig:
    log_range_intercept: float = 4.62927
    rcs_exponent: float = 0.19604
    log_range_altitude_slope: float = 0.05479


def calculate_detection_range_nm(
    altitude_ft: float, rcs_m2: float, config: RadarModelConfig
) -> float:
    return exp(
        config.log_range_intercept
        + config.rcs_exponent * log(rcs_m2)
        + config.log_range_altitude_slope * altitude_ft / ALTITUDE_UNIT_FT
    )
