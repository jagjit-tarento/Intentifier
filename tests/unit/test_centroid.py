"""Centroid computation unit tests."""

from __future__ import annotations

import numpy as np

from intentifier.centroid import compute_centroids, l2_normalize
from intentifier.data.intents import Intent, IntentBank


class FakeEmbedder:
    name = "fake"
    model_id = "fake-1"
    dim = 3

    def embed_texts(self, texts: list[str]) -> np.ndarray:
        # Deterministic: hash length into a simple vector pattern.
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
        source_path=__import__("pathlib").Path("x.yaml"),
    )
    ids, centroids, counts = compute_centroids(bank, FakeEmbedder())
    assert ids == ["a"]
    assert counts.tolist() == [2]
    # means of [2,1,1] and [4,2,1] = [3, 1.5, 1] then L2-normalized
    expected = l2_normalize(np.asarray([[3.0, 1.5, 1.0]], dtype=np.float32))
    assert np.allclose(centroids, expected)
