"""Cosine distance comparison (1 - cos similarity)."""

from __future__ import annotations

import numpy as np

from intentifier.centroid import l2_normalize


class CosineDistanceEngine:
    def rank(
        self,
        probe: np.ndarray,
        centroids: np.ndarray,
        intent_ids: list[str],
    ) -> list[tuple[str, float]]:
        if centroids.ndim != 2:
            raise ValueError(f"centroids must be 2-D, got {centroids.shape}")
        if len(intent_ids) != centroids.shape[0]:
            raise ValueError("intent_ids length must match centroids rows")

        probe = np.asarray(probe, dtype=np.float32).reshape(1, -1)
        if probe.shape[1] != centroids.shape[1]:
            raise ValueError(f"probe dim {probe.shape[1]} != centroid dim {centroids.shape[1]}")

        probe_n = l2_normalize(probe)[0]
        cents = l2_normalize(np.asarray(centroids, dtype=np.float32))
        # For unit vectors: cos = dot; distance = 1 - cos
        sims = cents @ probe_n
        distances = 1.0 - sims
        order = np.argsort(distances)
        return [(intent_ids[int(i)], float(distances[int(i)])) for i in order]
