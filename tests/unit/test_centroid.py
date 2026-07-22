"""Centroid computation unit tests."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from intentifier.centroid import (
    compute_capability_centroids,
    compute_centroids,
    l2_normalize,
)
from intentifier.data.intents import Intent, IntentBank


class FakeEmbedder:
    name = "fake"
    model_id = "fake-1"
    dim = 3

    def embed_texts(self, texts: list[str]) -> np.ndarray:
        rows = []
        for text in texts:
            n = float(len(text))
            rows.append([n, n / 2.0, 1.0])
        return np.asarray(rows, dtype=np.float32)


def test_l2_normalize_unit_rows() -> None:
    matrix = np.asarray([[3.0, 0.0, 0.0], [0.0, 4.0, 0.0]], dtype=np.float32)
    out = l2_normalize(matrix)
    norms = np.linalg.norm(out, axis=1)
    assert np.allclose(norms, 1.0)


def test_compute_centroids_means_examples_only() -> None:
    bank = IntentBank(
        version=2,
        capabilities={},
        intents={
            "a": Intent(
                intent_id="a",
                capability_id="cap_a",
                description="SHOULD NOT AFFECT VECTOR",
                examples=("aa", "aaaa"),
            )
        },
        source_path=Path("x.yaml"),
    )
    ids, centroids, counts, cap_ids = compute_centroids(bank, FakeEmbedder())
    assert ids == ["a"]
    assert cap_ids == ["cap_a"]
    assert counts.tolist() == [2]
    expected = l2_normalize(np.asarray([[3.0, 1.5, 1.0]], dtype=np.float32))
    assert np.allclose(centroids, expected)


def test_compute_capability_centroids_weighted_mean() -> None:
    # Two intents under same capability: means [1,0] and [0,1], weights 3 and 1
    intent_centroids = l2_normalize(np.asarray([[1.0, 0.0], [0.0, 1.0]], dtype=np.float32))
    counts = np.asarray([3, 1], dtype=np.int32)
    cap_centroids, cap_counts = compute_capability_centroids(
        intent_centroids=intent_centroids,
        example_counts=counts,
        intent_capability_ids=["nav", "nav"],
        capability_ids=["nav"],
    )
    assert cap_counts.tolist() == [4]
    raw = (3.0 * intent_centroids[0] + 1.0 * intent_centroids[1]) / 4.0
    expected = l2_normalize(raw.reshape(1, -1))
    assert np.allclose(cap_centroids, expected)


def test_compute_capability_centroids_multi_cap() -> None:
    intent_centroids = l2_normalize(
        np.asarray([[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]], dtype=np.float32)
    )
    counts = np.asarray([1, 1, 2], dtype=np.int32)
    cap_centroids, cap_counts = compute_capability_centroids(
        intent_centroids=intent_centroids,
        example_counts=counts,
        intent_capability_ids=["a", "b", "a"],
        capability_ids=["a", "b"],
    )
    assert cap_counts.tolist() == [3, 1]
    assert cap_centroids.shape == (2, 2)
