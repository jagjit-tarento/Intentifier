"""Artifact save/load unit tests."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from intentifier.artifacts import hash_intents_file, load_artifacts, save_artifacts
from intentifier.centroid import l2_normalize


class FakeEmbedder:
    name = "hf"
    model_id = "fake-mini"
    dim = 2


def test_hash_and_roundtrip(tmp_path: Path) -> None:
    intents = tmp_path / "intents.yaml"
    intents.write_text("version: 1\nintents: {}\n", encoding="utf-8")
    digest = hash_intents_file(intents)
    assert len(digest) == 64

    centroids = l2_normalize(np.asarray([[3.0, 4.0], [0.0, 2.0]], dtype=np.float32))
    counts = np.asarray([2, 1], dtype=np.int32)
    out_dir = tmp_path / "artifacts"
    save_artifacts(
        out_dir,
        intent_ids=["a", "b"],
        centroids=centroids,
        example_counts=counts,
        embedder=FakeEmbedder(),
        intents_path=intents,
        intents_hash=digest,
        example_count=3,
    )
    bundle = load_artifacts(out_dir)
    assert bundle.intent_ids == ["a", "b"]
    assert np.allclose(bundle.centroids, centroids)
    assert bundle.example_counts.tolist() == [2, 1]
    assert bundle.meta["schema_version"] == 1
    assert bundle.meta["embedder"] == "hf"
    assert bundle.meta["embedding_model"] == "fake-mini"
    assert bundle.meta["intents_hash"] == digest
    assert bundle.meta["intent_count"] == 2
    assert bundle.meta["example_count"] == 3
