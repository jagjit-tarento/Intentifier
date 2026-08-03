"""classify() unit tests with FakeEmbedder (no network)."""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pytest

from intentifier.artifacts import hash_intents_file, save_artifacts
from intentifier.centroid import compute_capability_centroids, l2_normalize
from intentifier.classify import ClassifyError, classify
from intentifier.compare.cosine import CosineDistanceEngine
from intentifier.config import Settings


class FakeEmbedder:
    name = "hf"
    model_id = "fake-mini"
    dim = 3

    def embed_texts(self, texts: list[str]) -> np.ndarray:
        rows = []
        for text in texts:
            lower = text.lower()
            if "mysore" in lower or "distance" in lower:
                rows.append([1.0, 0.0, 0.0])
            elif "song" in lower or "play" in lower:
                rows.append([0.0, 1.0, 0.0])
            elif "cascade" in lower or "drive settings" in lower:
                # Unit vector ~ [0.8, 0.6, 0] for cascade fixture
                rows.append([0.8, 0.6, 0.0])
            else:
                rows.append([0.0, 0.0, 1.0])
        return np.asarray(rows, dtype=np.float32)


def _settings(tmp_path: Path, *, model: str = "fake-mini") -> Settings:
    env = tmp_path / ".env"
    env.write_text(
        "\n".join(
            [
                "EMBEDDER=hf",
                f"EMBEDDING_MODEL={model}",
                "COMPARISON_METHOD=cosine_distance",
                "OPENAI_BASE_URL=https://api.openai.com/v1",
                "OPENAI_API_KEY=",
                "INTENTS_PATH=data/intents.yaml",
                "SENTENCES_PATH=data/sentences.txt",
                "ARTIFACTS_DIR=artifacts",
                "RESULTS_DIR=results",
                "VERIFY_HF=0",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    return Settings.load(env)


def _write_artifacts(tmp_path: Path, settings: Settings) -> tuple[Path, Path]:
    del settings  # signature kept for call-site clarity
    intents = tmp_path / "intents.yaml"
    intents.write_text(
        """
version: 2
capabilities:
  navigation:
    description: nav
    intents:
      distance:
        description: d
        examples: ["How far is Mysore from here?"]
  media:
    description: media
    intents:
      music_play:
        description: m
        examples: ["Play a song"]
""",
        encoding="utf-8",
    )
    centroids = l2_normalize(np.asarray([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0]], dtype=np.float32))
    counts = np.asarray([1, 1], dtype=np.int32)
    intent_ids = ["distance", "music_play"]
    intent_capability_ids = ["navigation", "media"]
    capability_ids = ["navigation", "media"]
    cap_centroids, cap_counts = compute_capability_centroids(
        intent_centroids=centroids,
        example_counts=counts,
        intent_capability_ids=intent_capability_ids,
        capability_ids=capability_ids,
    )
    out = tmp_path / "artifacts"
    save_artifacts(
        out,
        capability_ids=capability_ids,
        capability_centroids=cap_centroids,
        capability_example_counts=cap_counts,
        intent_ids=intent_ids,
        centroids=centroids,
        intent_capability_ids=intent_capability_ids,
        example_counts=counts,
        embedder=FakeEmbedder(),
        intents_path=intents,
        intents_hash=hash_intents_file(intents),
        example_count=2,
    )
    return out, intents


def test_classify_picks_capability_then_intent(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("EMBEDDER", raising=False)
    monkeypatch.delenv("EMBEDDING_MODEL", raising=False)
    settings = _settings(tmp_path)
    artifacts_dir, intents = _write_artifacts(tmp_path, settings)
    pred = classify(
        "How far is Mysore from here?",
        settings=settings,
        artifacts_dir=artifacts_dir,
        intents_path=intents,
        embedder=FakeEmbedder(),
    )
    assert pred.capability_id == "navigation"
    assert pred.intent_id == "distance"
    assert len(pred.top_k) == 1  # only distance under navigation
    assert pred.top_k[0][0] == "distance"
    assert pred.capability_top_k[0][0] == "navigation"
    assert len(pred.capability_top_k) == 2
    assert pred.embed_ms >= 0.0
    assert pred.classify_ms >= 0.0
    assert pred.total_ms >= 0.0
    assert math.isclose(pred.total_ms, pred.embed_ms + pred.classify_ms, abs_tol=1e-9)


def test_lexical_cue_overrides_wrong_capability(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``how far …`` forces distance even when embed nearest is places-like."""
    monkeypatch.delenv("EMBEDDER", raising=False)
    monkeypatch.delenv("EMBEDDING_MODEL", raising=False)
    settings = _settings(tmp_path)
    artifacts_dir, intents = _write_artifacts(tmp_path, settings)

    class PlacesBiasedEmbedder(FakeEmbedder):
        def embed_texts(self, texts: list[str]) -> np.ndarray:
            # Always point at a non-nav axis so hierarchy alone would miss distance.
            return np.asarray([[0.0, 0.0, 1.0]] * len(texts), dtype=np.float32)

    pred = classify(
        "how far church street",
        settings=settings,
        artifacts_dir=artifacts_dir,
        intents_path=intents,
        embedder=PlacesBiasedEmbedder(),
    )
    assert pred.capability_id == "navigation"
    assert pred.intent_id == "distance"
    assert pred.distance == 0.0


def test_hierarchy_cascade_differs_from_flat(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Stage-1 capability wins vehicle_settings even when flat nearest intent is nav."""
    monkeypatch.delenv("EMBEDDER", raising=False)
    monkeypatch.delenv("EMBEDDING_MODEL", raising=False)
    settings = _settings(tmp_path)
    intents = tmp_path / "intents.yaml"
    intents.write_text(
        """
version: 2
capabilities:
  navigation:
    description: nav
    intents:
      navigate_from_candidate:
        description: n
        examples: ["Take me there"]
  vehicle_settings:
    description: settings
    intents:
      open_drive_settings:
        description: s
        examples: ["Open drive settings"]
""",
        encoding="utf-8",
    )
    # Flat: probe closer to navigate_from_candidate than open_drive_settings
    # Stage-1: vehicle_settings capability closer than navigation
    intent_ids = ["navigate_from_candidate", "open_drive_settings"]
    intent_capability_ids = ["navigation", "vehicle_settings"]
    centroids = l2_normalize(np.asarray([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0]], dtype=np.float32))
    capability_ids = ["navigation", "vehicle_settings"]
    capability_centroids = l2_normalize(
        np.asarray([[1.0, 0.0, 0.0], [0.5, 0.8660254, 0.0]], dtype=np.float32)
    )
    counts = np.asarray([1, 1], dtype=np.int32)
    out = tmp_path / "artifacts"
    save_artifacts(
        out,
        capability_ids=capability_ids,
        capability_centroids=capability_centroids,
        capability_example_counts=counts,
        intent_ids=intent_ids,
        centroids=centroids,
        intent_capability_ids=intent_capability_ids,
        example_counts=counts,
        embedder=FakeEmbedder(),
        intents_path=intents,
        intents_hash=hash_intents_file(intents),
        example_count=2,
    )

    probe = FakeEmbedder().embed_texts(["cascade drive settings"])[0]
    flat = CosineDistanceEngine().rank(probe, centroids, intent_ids)
    assert flat[0][0] == "navigate_from_candidate"

    pred = classify(
        "cascade drive settings",
        settings=settings,
        artifacts_dir=out,
        intents_path=intents,
        embedder=FakeEmbedder(),
    )
    assert pred.capability_id == "vehicle_settings"
    assert pred.intent_id == "open_drive_settings"
    assert pred.top_k[0][0] == "open_drive_settings"
    assert len(pred.top_k) == 1


def test_empty_intent_subset_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("EMBEDDER", raising=False)
    monkeypatch.delenv("EMBEDDING_MODEL", raising=False)
    settings = _settings(tmp_path)
    intents = tmp_path / "intents.yaml"
    intents.write_text(
        """
version: 2
capabilities:
  navigation:
    description: nav
    intents:
      distance:
        description: d
        examples: ["How far is Mysore from here?"]
""",
        encoding="utf-8",
    )
    # Capability navigation wins, but map all intents to a different capability id
    centroids = l2_normalize(np.asarray([[1.0, 0.0, 0.0]], dtype=np.float32))
    counts = np.asarray([1], dtype=np.int32)
    out = tmp_path / "artifacts"
    save_artifacts(
        out,
        capability_ids=["navigation"],
        capability_centroids=centroids.copy(),
        capability_example_counts=counts,
        intent_ids=["distance"],
        centroids=centroids,
        intent_capability_ids=["media"],  # corrupt map
        example_counts=counts,
        embedder=FakeEmbedder(),
        intents_path=intents,
        intents_hash=hash_intents_file(intents),
        example_count=1,
    )
    with pytest.raises(ClassifyError, match="no intents under capability"):
        classify(
            "How far is Mysore from here?",
            settings=settings,
            artifacts_dir=out,
            intents_path=intents,
            embedder=FakeEmbedder(),
        )


def test_mismatch_embedding_model_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("EMBEDDING_MODEL", raising=False)
    settings = _settings(tmp_path, model="other-model")
    artifacts_dir, intents = _write_artifacts(tmp_path, settings)
    with pytest.raises(ClassifyError, match="embedding_model mismatch"):
        classify(
            "How far is Mysore from here?",
            settings=settings,
            artifacts_dir=artifacts_dir,
            intents_path=intents,
            embedder=FakeEmbedder(),
        )


def test_mismatch_intents_hash_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("EMBEDDING_MODEL", raising=False)
    settings = _settings(tmp_path)
    artifacts_dir, intents = _write_artifacts(tmp_path, settings)
    intents.write_text(intents.read_text(encoding="utf-8") + "# changed\n", encoding="utf-8")
    with pytest.raises(ClassifyError, match="intents_hash mismatch"):
        classify(
            "How far is Mysore from here?",
            settings=settings,
            artifacts_dir=artifacts_dir,
            intents_path=intents,
            embedder=FakeEmbedder(),
        )


def test_schema_version_1_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("EMBEDDING_MODEL", raising=False)
    settings = _settings(tmp_path)
    artifacts_dir, intents = _write_artifacts(tmp_path, settings)
    meta_path = artifacts_dir / "meta.json"
    meta_path.write_text(
        meta_path.read_text(encoding="utf-8").replace('"schema_version": 2', '"schema_version": 1'),
        encoding="utf-8",
    )
    with pytest.raises(ClassifyError, match="schema_version"):
        classify(
            "How far is Mysore from here?",
            settings=settings,
            artifacts_dir=artifacts_dir,
            intents_path=intents,
            embedder=FakeEmbedder(),
        )
