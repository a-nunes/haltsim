"""Stochastic wind and residual-noise helpers for synthetic models.

This module owns stochastic behavior driven by explicit RNG state for the
synthetic model layer. Concrete wind and residual-noise formulas are introduced
in later tasks; the module stays pure and does not perform IO, CLI parsing,
campaign orchestration, or stopping decisions.
"""

__all__: tuple[str, ...] = ()
