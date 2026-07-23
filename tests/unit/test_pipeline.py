"""Shared classify_and_log helper (mocked classify — no network)."""

from __future__ import annotations

from pathlib import Path

import pytest

from intentifier.classify import Prediction
from intentifier.config import Settings
from intentifier.pipeline import classify_and_log


def _settings(tmp_path: Path) -> Settings:
    env = tmp_path / ".env"
    env.write_text(
        "\n".join(
            [
                "EMBEDDER=hf",
                "EMBEDDING_MODEL=fake-mini",
                "COMPARISON_METHOD=cosine_distance",
                "OPENAI_BASE_URL=https://api.openai.com/v1",
                "OPENAI_API_KEY=",
                f"INTENTS_PATH={tmp_path / 'intents.yaml'}",
                f"SENTENCES_PATH={tmp_path / 'sentences.txt'}",
                f"ARTIFACTS_DIR={tmp_path / 'artifacts'}",
                f"RESULTS_DIR={tmp_path / 'results'}",
                "VERIFY_HF=0",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    (tmp_path / "intents.yaml").write_text("version: 1\nintents: {}\n", encoding="utf-8")
    (tmp_path / "sentences.txt").write_text("hello\n", encoding="utf-8")
    return Settings.load(env)


def test_classify_and_log_appends_tsv(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    settings = _settings(tmp_path)
    prediction = Prediction(
        capability_id="navigation",
        capability_distance=0.1,
        capability_top_k=[("navigation", 0.1), ("media", 0.4)],
        intent_id="distance",
        distance=0.12,
        top_k=[("distance", 0.12)],
        embed_ms=0.0,
        classify_ms=0.0,
        total_ms=0.0,
    )
    monkeypatch.setattr(
        "intentifier.pipeline.classify",
        lambda text, **kwargs: prediction,
    )

    out = classify_and_log("How far is Mysore?", "type", settings)
    assert out.intent_id == "distance"
    assert out.capability_id == "navigation"
    rows = (tmp_path / "results" / "runs.tsv").read_text(encoding="utf-8").splitlines()
    assert len(rows) == 2
    assert "\ttype\t" in rows[1]
    assert "How far is Mysore?" in rows[1]
    assert "\tnavigation\t" in rows[1]
    assert "distance" in rows[1]
    header = rows[0].split("\t")
    assert "predicted_capability" in header
    assert "top3_capabilities" in header
    assert header.index("predicted_capability") < header.index("predicted_intent")
    assert "embed_ms" in header
    assert "classify_ms" in header
    assert "total_ms" in header
    assert header.index("correct") < header.index("embed_ms")
    cols = rows[1].split("\t")
    by_name = dict(zip(header, cols, strict=True))
    assert by_name["embed_ms"] == "0.0"
    assert by_name["classify_ms"] == "0.0"
    assert by_name["total_ms"] == "0.0"
