import pandas as pd
import pytest

from sandbox_aero.stopping.statistics import calculate_checkpoint_evidence

TECHSPEC_HISTORY_FIELDS = [
    "batch_id",
    "cumulative_sample_count",
    "mean_estimate",
    "confidence_level",
    "ci_lower",
    "ci_upper",
    "ci_half_width",
    "relative_half_width",
    "relative_change",
]


def test_accumulated_batch_fuel_values_produce_checkpoint_history_fields():
    sample_results = pd.DataFrame(
        {
            "batch_id": [1, 1, 2, 2, 3, 3],
            "fuel_consumed": [100.0, 102.0, 104.0, 106.0, 108.0, 110.0],
        }
    )
    rows = []
    previous_mean_estimate = None

    for batch_id in sorted(sample_results["batch_id"].unique()):
        accumulated_fuel = sample_results.loc[
            sample_results["batch_id"] <= batch_id,
            "fuel_consumed",
        ]
        evidence = calculate_checkpoint_evidence(
            accumulated_fuel,
            confidence_level=0.95,
            previous_mean_estimate=previous_mean_estimate,
        )
        rows.append(
            {
                "batch_id": batch_id,
                "cumulative_sample_count": evidence.cumulative_sample_count,
                "mean_estimate": evidence.mean_estimate,
                "confidence_level": evidence.confidence_level,
                "ci_lower": evidence.ci_lower,
                "ci_upper": evidence.ci_upper,
                "ci_half_width": evidence.ci_half_width,
                "relative_half_width": evidence.relative_half_width,
                "relative_change": evidence.relative_change,
            }
        )
        previous_mean_estimate = evidence.mean_estimate

    history = pd.DataFrame(rows, columns=TECHSPEC_HISTORY_FIELDS)

    assert list(history.columns) == TECHSPEC_HISTORY_FIELDS
    assert history["batch_id"].to_list() == [1, 2, 3]
    assert history["cumulative_sample_count"].to_list() == [2, 4, 6]
    assert history["mean_estimate"].to_list() == pytest.approx([101.0, 103.0, 105.0])
    assert history["confidence_level"].to_list() == [0.95, 0.95, 0.95]
    assert history["ci_lower"].to_list() == pytest.approx(
        [88.29379526382531, 98.89147948647896, 101.07337138603936]
    )
    assert history["ci_upper"].to_list() == pytest.approx(
        [113.70620473617469, 107.10852051352104, 108.92662861396064]
    )
    assert history["ci_half_width"].to_list() == pytest.approx(
        [12.706204736174694, 4.108520513521041, 3.9266286139606486]
    )
    assert history["relative_half_width"].to_list() == pytest.approx(
        [0.12580400728885835, 0.03988854867496156, 0.037396462990101416]
    )
    assert pd.isna(history.loc[0, "relative_change"])
    assert history.loc[1:, "relative_change"].to_list() == pytest.approx(
        [0.019801980198019802, 0.019417475728155338]
    )
