"""Comparison engine protocol."""

from __future__ import annotations

from typing import Protocol, runtime_checkable

import numpy as np


@runtime_checkable
class ComparisonEngine(Protocol):
    def rank(
        self,
        probe: np.ndarray,
        centroids: np.ndarray,
        intent_ids: list[str],
    ) -> list[tuple[str, float]]:
        """Return (intent_id, distance) pairs sorted ascending by distance."""
        ...
