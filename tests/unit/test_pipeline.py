"""Shared classify_and_log / classify_and_extract helpers (mocked classify — no network)."""

from __future__ import annotations

from pathlib import Path

import pytest

from intentifier.args import extract_args
from intentifier.classify import Prediction
from intentifier.config import Settings
from intentifier.logging_tsv import TSV_COLUMNS
from intentifier.pipeline import classify_and_extract, classify_and_log, format_args_for_tsv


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


def _prediction(*, intent_id: str, capability_id: str = "navigation") -> Prediction:
    return Prediction(
        capability_id=capability_id,
        capability_distance=0.05,
        capability_top_k=[(capability_id, 0.05), ("media", 0.25)],
        intent_id=intent_id,
        distance=0.05,
        top_k=[(intent_id, 0.05), ("eta", 0.25)],
        embed_ms=0.0,
        classify_ms=0.0,
        total_ms=0.0,
    )


def test_classify_and_log_appends_tsv(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    settings = _settings(tmp_path)
    text = "How far is Mysore?"
    prediction = _prediction(intent_id="distance")
    monkeypatch.setattr(
        "intentifier.pipeline.classify",
        lambda text, **kwargs: prediction,
    )

    decision = classify_and_log(text, "type", settings)
    assert decision.prediction.intent_id == "distance"
    assert decision.prediction.capability_id == "navigation"
    assert decision.args_result.args == {"destination": "Mysore"}
    assert decision.args_result.missing_required == ()
    assert decision.route == "direct"
    assert decision.llm_used is False
    assert "Invoked navigation.distance" in decision.response_text
    rows = (tmp_path / "results" / "runs.tsv").read_text(encoding="utf-8").splitlines()
    assert len(rows) == 2
    assert "\ttype\t" in rows[1]
    assert "How far is Mysore?" in rows[1]
    assert "\tnavigation\t" in rows[1]
    assert "distance" in rows[1]
    header = rows[0].split("\t")
    assert header == list(TSV_COLUMNS)
    assert "predicted_capability" in header
    assert "top3_capabilities" in header
    assert header.index("predicted_capability") < header.index("predicted_intent")
    assert "embed_ms" in header
    assert "classify_ms" in header
    assert "total_ms" in header
    assert "args_json" in header
    assert "missing_required" in header
    assert "extract_confidence" in header
    assert "route" in header
    assert "tool_action" in header
    assert "llm_used" in header
    assert "response_text" in header
    assert header.index("correct") < header.index("embed_ms")
    assert header.index("total_ms") < header.index("args_json")
    assert header.index("missing_required") < header.index("extract_confidence")
    assert header.index("tool_action") < header.index("llm_used")
    cols = rows[1].split("\t")
    by_name = dict(zip(header, cols, strict=True))
    assert by_name["embed_ms"] == "0.0"
    assert by_name["classify_ms"] == "0.0"
    assert by_name["total_ms"] == "0.0"
    expected_json, expected_missing = format_args_for_tsv(extract_args(text, "distance"))
    assert by_name["args_json"] == expected_json
    assert by_name["missing_required"] == expected_missing
    assert by_name["args_json"] == '{"destination":"Mysore"}'
    assert by_name["missing_required"] == ""
    assert by_name["route"] == "direct"
    assert float(by_name["extract_confidence"]) >= 0.75
    assert by_name["tool_action"] == "navigation.distance"
    assert by_name["llm_used"] == "false"
    assert "Invoked navigation.distance" in by_name["response_text"]


def test_classify_and_extract_passes_nlp(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from dataclasses import replace

    settings = replace(_settings(tmp_path), extract_engine="spacy")
    monkeypatch.setattr(
        "intentifier.pipeline.classify",
        lambda text, **kwargs: _prediction(intent_id="distance"),
    )
    seen: dict[str, object] = {}
    sentinel = object()

    def fake_extract(text, intent_id, schema=None, *, extract_engine=None, nlp=None, settings=None):
        seen["extract_engine"] = extract_engine
        seen["nlp"] = nlp
        return extract_args(text, intent_id)

    monkeypatch.setattr("intentifier.pipeline.extract_args", fake_extract)
    _prediction_out, _args = classify_and_extract("How far is Mysore?", settings, nlp=sentinel)
    assert seen["extract_engine"] == "spacy"
    assert seen["nlp"] is sentinel

    settings = _settings(tmp_path)
    text = "How far is Mysore?"
    monkeypatch.setattr(
        "intentifier.pipeline.classify",
        lambda text, **kwargs: _prediction(intent_id="distance"),
    )
    prediction, args_result = classify_and_extract(text, settings)
    assert prediction.intent_id == "distance"
    assert args_result.args == {"destination": "Mysore"}
    assert args_result.missing_required == ()
    assert args_result.cara_action == "navigation.distance"


def test_classify_and_extract_non_slice_extracts(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Non-_RULES intents use the type platform (INIT-008 W3)."""
    settings = _settings(tmp_path)
    monkeypatch.setattr(
        "intentifier.pipeline.classify",
        lambda text, **kwargs: _prediction(intent_id="music_play", capability_id="media"),
    )
    prediction, args_result = classify_and_extract("Play a song", settings)
    assert prediction.intent_id == "music_play"
    assert args_result.cara_action == "media.play"
    assert args_result.args == {"query": "song"}
    assert args_result.missing_required == ()
    assert args_result.rule_strength == 0.9

    decision = classify_and_log("Play a song", "type", settings)
    assert decision.prediction.intent_id == "music_play"
    assert decision.args_result.args == {"query": "song"}
    assert decision.args_result.missing_required == ()
    assert decision.route == "direct"
    assert decision.llm_used is False
    rows = (tmp_path / "results" / "runs.tsv").read_text(encoding="utf-8").splitlines()
    by_name = dict(zip(rows[0].split("\t"), rows[1].split("\t"), strict=True))
    assert by_name["args_json"] == '{"query":"song"}'
    assert by_name["missing_required"] == ""
    assert by_name["route"] == "direct"
    assert by_name["tool_action"] == "media.play"
    assert by_name["llm_used"] == "false"
    assert "Invoked media.play" in by_name["response_text"]
