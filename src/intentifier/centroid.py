"""Centroid computation from example embeddings."""

from __future__ import annotations

import numpy as np

from intentifier.data.intents import IntentBank
from intentifier.embedders.base import Embedder


def l2_normalize(matrix: np.ndarray, *, eps: float = 1e-12) -> np.ndarray:
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    return (matrix / np.maximum(norms, eps)).astype(np.float32)


def compute_centroids(
    bank: IntentBank,
    embedder: Embedder,
) -> tuple[list[str], np.ndarray, np.ndarray]:
    """Return intent_ids, L2-normalized centroids (N, D), example_counts (N,).

    Description text is never embedded.
    """
    intent_ids: list[str] = []
    centroids: list[np.ndarray] = []
    counts: list[int] = []

    for intent_id, intent in bank.intents.items():
        examples = list(intent.examples)
        vectors = embedder.embed_texts(examples)
        if vectors.ndim != 2 or vectors.shape[0] != len(examples):
            raise ValueError(
                f"Embedder returned shape {vectors.shape} for {len(examples)} examples "
                f"(intent={intent_id})"
            )
        mean = vectors.mean(axis=0, dtype=np.float64).astype(np.float32)
        intent_ids.append(intent_id)
        centroids.append(mean)
        counts.append(len(examples))

    matrix = l2_normalize(np.stack(centroids, axis=0))
    return intent_ids, matrix, np.asarray(counts, dtype=np.int32)
