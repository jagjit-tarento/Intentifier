"""Artifact save/load unit tests (schema_version 2)."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from intentifier.artifacts import hash_intents_file, load_artifacts, save_artifacts
from intentifier.centroid import compute_capability_centroids, l2_normalize


class FakeEmbedder:
    name = "hf"
    model_id = "fake-mini"
    dim = 2


def test_hash_and_roundtrip(tmp_path: Path) -> None:
    intents = tmp_path / "intents.yaml"
    intents.write_text("version: 2\ncapabilities: {}\n", encoding="utf-8")
    digest = hash_intents_file(intents)
    assert len(digest) == 64

    centroids = l2_normalize(np.asarray([[3.0, 4.0], [0.0, 2.0]], dtype=np.float32))
    counts = np.asarray([2, 1], dtype=np.int32)
    intent_capability_ids = ["cap_a", "cap_b"]
    capability_ids = ["cap_a", "cap_b"]
    cap_centroids, cap_counts = compute_capability_centroids(
        intent_centroids=centroids,
        example_counts=counts,
        intent_capability_ids=intent_capability_ids,
        capability_ids=capability_ids,
    )
    out_dir = tmp_path / "artifacts"
    save_artifacts(
        out_dir,
        capability_ids=capability_ids,
        capability_centroids=cap_centroids,
        capability_example_counts=cap_counts,
        intent_ids=["a", "b"],
        centroids=centroids,
        intent_capability_ids=intent_capability_ids,
        example_counts=counts,
        embedder=FakeEmbedder(),
        intents_path=intents,
        intents_hash=digest,
        example_count=3,
    )
    bundle = load_artifacts(out_dir)
    assert bundle.intent_ids == ["a", "b"]
    assert bundle.capability_ids == ["cap_a", "cap_b"]
    assert bundle.intent_capability_ids == ["cap_a", "cap_b"]
    assert np.allclose(bundle.centroids, centroids)
    assert np.allclose(bundle.capability_centroids, cap_centroids)
    assert bundle.example_counts.tolist() == [2, 1]
    assert bundle.meta["schema_version"] == 2
    assert bundle.meta["capability_count"] == 2
    assert bundle.meta["intent_count"] == 2
    assert bundle.meta["embedder"] == "hf"
    assert bundle.meta["intents_hash"] == digest

    with np.load(out_dir / "intent_centroids.npz", allow_pickle=True) as data:
        assert "intent_centroids" in data.files
        assert np.allclose(data["intent_centroids"], centroids)


def test_load_rejects_schema_1_meta(tmp_path: Path) -> None:
    out = tmp_path / "artifacts"
    out.mkdir()
    np.savez(
        out / "intent_centroids.npz",
        intent_ids=np.asarray(["a"], dtype=object),
        centroids=np.asarray([[1.0, 0.0]], dtype=np.float32),
        example_counts=np.asarray([1], dtype=np.int32),
    )
    (out / "meta.json").write_text('{"schema_version": 1, "intents_hash": "x"}\n', encoding="utf-8")
    with pytest.raises(ValueError, match="schema_version"):
        load_artifacts(out)
