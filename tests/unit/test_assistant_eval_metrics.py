"""FakeEmbedder suite harness + metrics math (INIT-008 W1)."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from intentifier.artifacts import hash_intents_file, save_artifacts
from intentifier.centroid import compute_capability_centroids, l2_normalize
from intentifier.classify import classify
from intentifier.config import Settings
from intentifier.eval.assistant_suite import (
    EvalPrediction,
    EvalRow,
    load_assistant_eval,
    score_by_capability,
    score_predictions,
)


class SuiteFakeEmbedder:
    """Maps probe keywords to fixed unit vectors aligned with mini centroids."""

    name = "hf"
    model_id = "fake-suite"
    dim = 3

    def embed_texts(self, texts: list[str]) -> np.ndarray:
        rows = []
        for text in texts:
            lower = text.lower()
            if "church" in lower or "lal bagh" in lower or "distance" in lower:
                rows.append([1.0, 0.0, 0.0])
            elif "tesla" in lower or "mall" in lower or "places" in lower:
                rows.append([0.0, 1.0, 0.0])
            elif "volume" in lower:
                rows.append([0.0, 0.0, 1.0])
            else:
                rows.append([0.5, 0.5, 0.0])
        return np.asarray(rows, dtype=np.float32)


def _settings(tmp_path: Path) -> Settings:
    env = tmp_path / ".env"
    env.write_text(
        "\n".join(
            [
                "EMBEDDER=hf",
                "EMBEDDING_MODEL=fake-suite",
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


def _write_mini_artifacts(tmp_path: Path) -> tuple[Path, Path]:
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
        examples: ["How far is church street from here?"]
  places:
    description: places
    intents:
      places_search_text:
        description: p
        examples: ["Find Tesla nearby"]
  media:
    description: media
    intents:
      set_volume:
        description: v
        examples: ["Set the volume to 50 percent"]
""",
        encoding="utf-8",
    )
    centroids = l2_normalize(
        np.asarray([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]], dtype=np.float32)
    )
    counts = np.asarray([1, 1, 1], dtype=np.int32)
    intent_ids = ["distance", "places_search_text", "set_volume"]
    intent_capability_ids = ["navigation", "places", "media"]
    capability_ids = ["navigation", "places", "media"]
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
        embedder=SuiteFakeEmbedder(),
        intents_path=intents,
        intents_hash=hash_intents_file(intents),
        example_count=3,
    )
    return out, intents


def test_score_predictions_math() -> None:
    rows = [
        EvalRow("a", "navigation", "distance", "{}", "", "", 1),
        EvalRow("b", "media", "set_volume", "{}", "", "", 2),
        EvalRow("c", "places", "places_search_text", "{}", "", "", 3),
        EvalRow("d", "knowledge", "live_data", "{}", "", "", 4),
    ]
    preds = [
        EvalPrediction("navigation", "distance", embed_ms=10.0),
        EvalPrediction("media", "open_audio_settings", embed_ms=20.0),
        EvalPrediction("places", "places_search_text", embed_ms=30.0),
        EvalPrediction("profile", "save_preferences", embed_ms=40.0),
    ]
    metrics = score_predictions(rows, preds)
    assert metrics.n == 4
    assert metrics.capability_correct == 3
    assert metrics.intent_correct == 2
    assert metrics.capability_top1 == pytest.approx(0.75)
    assert metrics.intent_top1 == pytest.approx(0.5)
    assert metrics.embed_ms_mean == pytest.approx(25.0)
    assert metrics.embed_ms_p50 == pytest.approx(25.0)
    assert metrics.embed_ms_p95 == pytest.approx(38.5)


def test_score_predictions_length_mismatch() -> None:
    rows = [EvalRow("a", "navigation", "distance", "{}", "", "", 1)]
    with pytest.raises(ValueError, match="length mismatch"):
        score_predictions(rows, [])


def test_score_by_capability_table() -> None:
    rows = [
        EvalRow("a", "navigation", "distance", "{}", "", "", 1),
        EvalRow("b", "navigation", "navigate_direct", "{}", "", "", 2),
        EvalRow("c", "media", "set_volume", "{}", "", "", 3),
    ]
    preds = [
        EvalPrediction("navigation", "distance"),
        EvalPrediction("places", "places_search_text"),
        EvalPrediction("media", "set_volume"),
    ]
    by_cap = score_by_capability(rows, preds)
    assert [c.capability_id for c in by_cap] == ["media", "navigation"]
    nav = by_cap[1]
    assert nav.n == 2
    assert nav.capability_correct == 1
    assert nav.intent_correct == 1
    assert nav.capability_top1 == pytest.approx(0.5)
    assert nav.intent_top1 == pytest.approx(0.5)
    media = by_cap[0]
    assert media.n == 1
    assert media.capability_top1 == pytest.approx(1.0)
    assert media.intent_top1 == pytest.approx(1.0)


def test_fake_embedder_suite_harness(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("EMBEDDER", raising=False)
    monkeypatch.delenv("EMBEDDING_MODEL", raising=False)
    settings = _settings(tmp_path)
    artifacts_dir, intents_path = _write_mini_artifacts(tmp_path)
    embedder = SuiteFakeEmbedder()

    mini_rows = [
        EvalRow(
            "How far is church street from here?",
            "navigation",
            "distance",
            "{}",
            "",
            "",
            1,
        ),
        EvalRow("Find Tesla nearby", "places", "places_search_text", "{}", "", "", 2),
        EvalRow(
            "Set the volume to 50 percent",
            "media",
            "set_volume",
            "{}",
            "",
            "",
            3,
        ),
    ]
    predictions: list[EvalPrediction] = []
    for row in mini_rows:
        pred = classify(
            row.utterance,
            settings=settings,
            artifacts_dir=artifacts_dir,
            intents_path=intents_path,
            embedder=embedder,
        )
        predictions.append(
            EvalPrediction(
                capability_id=pred.capability_id,
                intent_id=pred.intent_id,
                embed_ms=pred.embed_ms,
                classify_ms=pred.classify_ms,
            )
        )

    metrics = score_predictions(mini_rows, predictions)
    assert metrics.intent_top1 == pytest.approx(1.0)
    assert metrics.capability_top1 == pytest.approx(1.0)
    assert metrics.embed_ms_mean is not None


def test_full_fixture_loads_for_metrics_pipeline() -> None:
    """Smoke: real fixture parses; metrics accept zero-length timings."""
    fixture = Path(__file__).resolve().parents[2] / "tests" / "fixtures" / "assistant_eval.tsv"
    rows = load_assistant_eval(fixture)
    preds = [EvalPrediction(r.expected_capability, r.expected_intent) for r in rows]
    metrics = score_predictions(rows, preds)
    assert metrics.intent_top1 == pytest.approx(1.0)
    assert metrics.embed_ms_mean is None
