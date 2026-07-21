"""classify() unit tests with FakeEmbedder (no network)."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from intentifier.artifacts import hash_intents_file, save_artifacts
from intentifier.centroid import l2_normalize
from intentifier.classify import ClassifyError, classify
from intentifier.config import Settings


class FakeEmbedder:
    name = "hf"
    model_id = "fake-mini"
    dim = 3

    def embed_texts(self, texts: list[str]) -> np.ndarray:
        rows = []
        for text in texts:
            if "mysore" in text.lower() or "distance" in text.lower():
                rows.append([1.0, 0.0, 0.0])
            elif "song" in text.lower() or "play" in text.lower():
                rows.append([0.0, 1.0, 0.0])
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
    intents = tmp_path / "intents.yaml"
    intents.write_text(
        """
version: 1
intents:
  distance:
    description: d
    examples: ["How far is Mysore from here?"]
  music_play:
    description: m
    examples: ["Play a song"]
""",
        encoding="utf-8",
    )
    centroids = l2_normalize(np.asarray([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0]], dtype=np.float32))
    counts = np.asarray([1, 1], dtype=np.int32)
    out = tmp_path / "artifacts"
    save_artifacts(
        out,
        intent_ids=["distance", "music_play"],
        centroids=centroids,
        example_counts=counts,
        embedder=FakeEmbedder(),
        intents_path=intents,
        intents_hash=hash_intents_file(intents),
        example_count=2,
    )
    return out, intents


def test_classify_picks_nearest_intent(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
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
    assert pred.intent_id == "distance"
    assert len(pred.top_k) == 2
    assert pred.top_k[0][0] == "distance"
    assert pred.distance <= pred.top_k[1][1]


def test_mismatch_embedding_model_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("EMBEDDING_MODEL", raising=False)
    settings = _settings(tmp_path, model="other-model")
    artifacts_dir, intents = _write_artifacts(tmp_path, settings)
    # Artifacts were written with FakeEmbedder model_id fake-mini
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
