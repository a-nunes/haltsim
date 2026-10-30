"""Real AsaPy ``basic_stop`` rule, reimplemented locally for the final rounds.

Same cumulative mean and sample deviation as the AsaPy-inspired port, with a strict
comparison and no minimum sample size (decision of 2026-10-30, item 10). The first
check happens at the second batch, because the rule needs a previous accumulated state.
"""

from dataclasses import dataclass

from sandbox_aero.stopping.asapy_inspired_procedure import (
    AsapyInspiredConfig,
    AsapyInspiredProcedure,
)
from sandbox_aero.stopping.contracts import DEFAULT_ASAPY_THRESHOLD, DEFAULT_CONFIDENCE_LEVEL
from sandbox_aero.stopping.criteria import asapy_basic_stop_is_reached
from sandbox_aero.stopping.statistics import CheckpointEvidence

_NO_MINIMUM = 1


@dataclass(frozen=True)
class AsapyBasicStopConfig:
    batch_size: int
    asapy_threshold: float = DEFAULT_ASAPY_THRESHOLD
    confidence_level: float = DEFAULT_CONFIDENCE_LEVEL


class AsapyBasicStopProcedure(AsapyInspiredProcedure):
    def __init__(self, config: AsapyBasicStopConfig) -> None:
        if not isinstance(config, AsapyBasicStopConfig):
            raise ValueError("config must be a AsapyBasicStopConfig")
        super().__init__(
            AsapyInspiredConfig(
                _NO_MINIMUM, config.batch_size, config.asapy_threshold, config.confidence_level
            )
        )

    def _is_stable(self, evidence: CheckpointEvidence) -> bool:
        return asapy_basic_stop_is_reached(evidence, threshold=self.config.asapy_threshold)
