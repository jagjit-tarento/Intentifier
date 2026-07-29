"""FakeEmbedder collision fixtures for INIT-008 W2 bank hygiene."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from intentifier.artifacts import hash_intents_file, save_artifacts
from intentifier.centroid import compute_capability_centroids, l2_normalize
from intentifier.classify import classify
from intentifier.config import Settings


class CollisionFakeEmbedder:
    """Keyword vectors aligned with mini collision centroids (structure only)."""

    name = "hf"
    model_id = "fake-collision"
    dim = 4

    def embed_texts(self, texts: list[str]) -> np.ndarray:
        rows = []
        for text in texts:
            lower = text.lower()
            if "volume" in lower and "settings" not in lower and "equalizer" not in lower:
                rows.append([1.0, 0.0, 0.0, 0.0])
            elif "equalizer" in lower or "audio settings" in lower or "sound settings" in lower:
                rows.append([0.0, 1.0, 0.0, 0.0])
            elif "vehicle" in lower or ("car" in lower and "status" in lower):
                rows.append([0.0, 0.0, 1.0, 0.0])
            elif "flight" in lower:
                rows.append([0.0, 0.0, 0.0, 1.0])
            elif "fruit" in lower or "vegetables" in lower or "homework" in lower:
                rows.append([0.5, 0.5, 0.0, 0.0])
            else:
                rows.append([0.25, 0.25, 0.25, 0.25])
        return np.asarray(rows, dtype=np.float32)


def _settings(tmp_path: Path) -> Settings:
    env = tmp_path / ".env"
    env.write_text(
        "\n".join(
            [
                "EMBEDDER=hf",
                "EMBEDDING_MODEL=fake-collision",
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


def _write_volume_bank(tmp_path: Path) -> tuple[Path, Path]:
    intents = tmp_path / "intents.yaml"
    intents.write_text(
        """
version: 2
capabilities:
  media:
    description: media
    intents:
      set_volume:
        description: v
        examples: ["Set the volume to 50 percent"]
  vehicle_settings:
    description: settings
    intents:
      open_audio_settings:
        description: a
        examples: ["Open the audio equalizer screen"]
""",
        encoding="utf-8",
    )
    centroids = l2_normalize(
        np.asarray([[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0]], dtype=np.float32)
    )
    counts = np.asarray([1, 1], dtype=np.int32)
    intent_ids = ["set_volume", "open_audio_settings"]
    intent_capability_ids = ["media", "vehicle_settings"]
    capability_ids = ["media", "vehicle_settings"]
    cap_centroids, cap_counts = compute_capability_centroids(
        intent_centroids=centroids,
        example_counts=counts,
        intent_capability_ids=intent_capability_ids,
        capability_ids=capability_ids,
    )
    out = tmp_path / "artifacts-volume"
    save_artifacts(
        out,
        capability_ids=capability_ids,
        capability_centroids=cap_centroids,
        capability_example_counts=cap_counts,
        intent_ids=intent_ids,
        centroids=centroids,
        intent_capability_ids=intent_capability_ids,
        example_counts=counts,
        embedder=CollisionFakeEmbedder(),
        intents_path=intents,
        intents_hash=hash_intents_file(intents),
        example_count=2,
    )
    return out, intents


def _write_status_bank(tmp_path: Path) -> tuple[Path, Path]:
    intents = tmp_path / "intents-status.yaml"
    intents.write_text(
        """
version: 2
capabilities:
  vehicle_control:
    description: vehicle
    intents:
      vehicle_status:
        description: vs
        examples: ["What is my car status?"]
  travel:
    description: travel
    intents:
      flight_status:
        description: fs
        examples: ["What's the status of a flight EY233?"]
""",
        encoding="utf-8",
    )
    centroids = l2_normalize(
        np.asarray([[0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]], dtype=np.float32)
    )
    counts = np.asarray([1, 1], dtype=np.int32)
    intent_ids = ["vehicle_status", "flight_status"]
    intent_capability_ids = ["vehicle_control", "travel"]
    capability_ids = ["vehicle_control", "travel"]
    cap_centroids, cap_counts = compute_capability_centroids(
        intent_centroids=centroids,
        example_counts=counts,
        intent_capability_ids=intent_capability_ids,
        capability_ids=capability_ids,
    )
    out = tmp_path / "artifacts-status"
    save_artifacts(
        out,
        capability_ids=capability_ids,
        capability_centroids=cap_centroids,
        capability_example_counts=cap_counts,
        intent_ids=intent_ids,
        centroids=centroids,
        intent_capability_ids=intent_capability_ids,
        example_counts=counts,
        embedder=CollisionFakeEmbedder(),
        intents_path=intents,
        intents_hash=hash_intents_file(intents),
        example_count=2,
    )
    return out, intents


def _write_unsupported_bank(tmp_path: Path) -> tuple[Path, Path]:
    intents = tmp_path / "intents-oos.yaml"
    intents.write_text(
        """
version: 2
capabilities:
  unsupported:
    description: oos
    intents:
      out_of_scope:
        description: o
        examples: ["I want to buy some fruit and vegetables for dinner"]
  places:
    description: places
    intents:
      on_route_places:
        description: r
        examples: ["restaurants between here and Lalbagh"]
""",
        encoding="utf-8",
    )
    # fruit → [0.5,0.5,0,0]; put out_of_scope centroid there; on_route elsewhere
    centroids = l2_normalize(
        np.asarray([[0.5, 0.5, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0]], dtype=np.float32)
    )
    counts = np.asarray([1, 1], dtype=np.int32)
    intent_ids = ["out_of_scope", "on_route_places"]
    intent_capability_ids = ["unsupported", "places"]
    capability_ids = ["unsupported", "places"]
    cap_centroids, cap_counts = compute_capability_centroids(
        intent_centroids=centroids,
        example_counts=counts,
        intent_capability_ids=intent_capability_ids,
        capability_ids=capability_ids,
    )
    out = tmp_path / "artifacts-oos"
    save_artifacts(
        out,
        capability_ids=capability_ids,
        capability_centroids=cap_centroids,
        capability_example_counts=cap_counts,
        intent_ids=intent_ids,
        centroids=centroids,
        intent_capability_ids=intent_capability_ids,
        example_counts=counts,
        embedder=CollisionFakeEmbedder(),
        intents_path=intents,
        intents_hash=hash_intents_file(intents),
        example_count=2,
    )
    return out, intents


def test_volume_probe_not_audio_settings(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("EMBEDDER", raising=False)
    monkeypatch.delenv("EMBEDDING_MODEL", raising=False)
    settings = _settings(tmp_path)
    artifacts_dir, intents_path = _write_volume_bank(tmp_path)
    pred = classify(
        "Set the volume to 50 percent",
        settings=settings,
        artifacts_dir=artifacts_dir,
        intents_path=intents_path,
        embedder=CollisionFakeEmbedder(),
    )
    assert pred.intent_id == "set_volume"
    assert pred.capability_id == "media"


def test_vehicle_status_not_flight(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("EMBEDDER", raising=False)
    monkeypatch.delenv("EMBEDDING_MODEL", raising=False)
    settings = _settings(tmp_path)
    artifacts_dir, intents_path = _write_status_bank(tmp_path)
    pred = classify(
        "What is my car status?",
        settings=settings,
        artifacts_dir=artifacts_dir,
        intents_path=intents_path,
        embedder=CollisionFakeEmbedder(),
    )
    assert pred.intent_id == "vehicle_status"


def test_shopping_fruit_is_out_of_scope(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("EMBEDDER", raising=False)
    monkeypatch.delenv("EMBEDDING_MODEL", raising=False)
    settings = _settings(tmp_path)
    artifacts_dir, intents_path = _write_unsupported_bank(tmp_path)
    pred = classify(
        "I want to buy some fruit and vegetables for dinner",
        settings=settings,
        artifacts_dir=artifacts_dir,
        intents_path=intents_path,
        embedder=CollisionFakeEmbedder(),
    )
    assert pred.intent_id == "out_of_scope"
    assert pred.capability_id == "unsupported"
