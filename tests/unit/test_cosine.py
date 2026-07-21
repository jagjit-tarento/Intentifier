"""CosineDistanceEngine unit tests."""

from __future__ import annotations

import numpy as np

from intentifier.centroid import l2_normalize
from intentifier.compare.cosine import CosineDistanceEngine


def test_cosine_distance_argmin_and_order() -> None:
    engine = CosineDistanceEngine()
    # Orthonormal-ish centroids after normalize
    centroids = l2_normalize(
        np.asarray(
            [
                [1.0, 0.0, 0.0],
                [0.0, 1.0, 0.0],
                [0.0, 0.0, 1.0],
            ],
            dtype=np.float32,
        )
    )
    probe = np.asarray([0.0, 2.0, 0.0], dtype=np.float32)
    ranking = engine.rank(probe, centroids, ["a", "b", "c"])
    assert [i for i, _ in ranking] == ["b", "a", "c"] or ranking[0][0] == "b"
    assert ranking[0][0] == "b"
    assert ranking[0][1] < ranking[1][1] <= ranking[2][1]
    # Exact match on axis → distance ~ 0
    assert ranking[0][1] < 1e-5


def test_top_ordering_with_similar_vectors() -> None:
    engine = CosineDistanceEngine()
    centroids = l2_normalize(
        np.asarray(
            [
                [1.0, 0.1, 0.0],
                [1.0, 0.0, 0.0],
                [0.0, 1.0, 0.0],
            ],
            dtype=np.float32,
        )
    )
    probe = np.asarray([1.0, 0.0, 0.0], dtype=np.float32)
    ranking = engine.rank(probe, centroids, ["near", "exact", "ortho"])
    assert ranking[0][0] == "exact"
    assert len(ranking) == 3
