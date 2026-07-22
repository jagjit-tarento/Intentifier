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
) -> tuple[list[str], np.ndarray, np.ndarray, list[str]]:
    """Return intent_ids, L2-normalized centroids (N, D), example_counts, intent_capability_ids.

    Description text is never embedded.
    """
    intent_ids: list[str] = []
    intent_capability_ids: list[str] = []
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
        intent_capability_ids.append(intent.capability_id)
        centroids.append(mean)
        counts.append(len(examples))

    matrix = l2_normalize(np.stack(centroids, axis=0))
    return intent_ids, matrix, np.asarray(counts, dtype=np.int32), intent_capability_ids


def compute_capability_centroids(
    *,
    intent_centroids: np.ndarray,
    example_counts: np.ndarray,
    intent_capability_ids: list[str],
    capability_ids: list[str],
) -> tuple[np.ndarray, np.ndarray]:
    """Weighted mean of intent centroids by example_counts, then L2-normalize.

    Equivalent to the mean of all child example embeddings when intent centroids
    are arithmetic means of those examples.
    """
    if intent_centroids.ndim != 2:
        raise ValueError(f"intent_centroids must be 2-D, got {intent_centroids.shape}")
    n = intent_centroids.shape[0]
    if len(intent_capability_ids) != n or example_counts.shape[0] != n:
        raise ValueError("intent rows, capability ids, and example_counts length mismatch")
    if not capability_ids:
        raise ValueError("capability_ids must be non-empty")

    cap_centroids: list[np.ndarray] = []
    cap_counts: list[int] = []

    for cap_id in capability_ids:
        mask = np.asarray([cid == cap_id for cid in intent_capability_ids], dtype=bool)
        if not np.any(mask):
            raise ValueError(f"capability {cap_id!r} has no intent rows")
        weights = example_counts[mask].astype(np.float64)
        total = float(weights.sum())
        if total <= 0:
            raise ValueError(f"capability {cap_id!r} has zero example_count weight")
        weighted = (intent_centroids[mask].astype(np.float64) * weights[:, None]).sum(axis=0)
        mean = (weighted / total).astype(np.float32)
        cap_centroids.append(mean)
        cap_counts.append(int(total))

    matrix = l2_normalize(np.stack(cap_centroids, axis=0))
    return matrix, np.asarray(cap_counts, dtype=np.int32)
