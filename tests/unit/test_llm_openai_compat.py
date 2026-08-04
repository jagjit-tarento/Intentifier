"""OpenAICompatLlmPort mocked httpx tests (INIT-008 W5)."""

from __future__ import annotations

import json
from pathlib import Path

import httpx
import pytest

from intentifier.args.types import ArgsResult
from intentifier.classify import Prediction
from intentifier.config import Settings
from intentifier.llm import OpenAICompatLlmPort, build_llm_port
from intentifier.llm.repair import apply_repair_fills, validate_structured_repair


def _prediction(intent_id: str = "music_play") -> Prediction:
    return Prediction(
        capability_id="media",
        capability_distance=0.2,
        capability_top_k=[("media", 0.2)],
        intent_id=intent_id,
        distance=0.2,
        top_k=[(intent_id, 0.2)],
        embed_ms=0.0,
        classify_ms=0.0,
        total_ms=0.0,
    )


def _handler(request: httpx.Request) -> httpx.Response:
    payload = json.loads(request.content.decode("utf-8"))
    user = payload["messages"][-1]["content"]
    if "predicted_intent" in user or "missing_required" in user:
        content = '{"intent": "music_play", "args": {"query": "Believer"}}'
    else:
        content = "Here is a short answer."
    return httpx.Response(
        200,
        json={"choices": [{"message": {"content": content}}]},
    )


def test_openai_repair_fills_missing_only() -> None:
    client = httpx.Client(transport=httpx.MockTransport(_handler))
    port = OpenAICompatLlmPort(
        model_id="gpt-4o-mini",
        api_key="sk-test",
        base_url="https://example.test/v1",
        client=client,
    )
    args = ArgsResult(
        intent_id="music_play",
        cara_action="media.play",
        args={},
        missing_required=("query",),
        rule_strength=0.3,
    )
    repair = port.repair_or_decide("Play Believer", _prediction(), args)
    assert repair.ready is True
    assert repair.args_result.intent_id == "music_play"
    assert repair.args_result.args == {"query": "Believer"}
    assert repair.args_result.missing_required == ()
    port.close()


def test_apply_repair_fills_drops_unknown_keys() -> None:
    args = ArgsResult(
        intent_id="music_play",
        cara_action="media.play",
        args={},
        missing_required=("query",),
        rule_strength=0.3,
    )
    decision = apply_repair_fills(args, {"query": "jazz", "extra": "nope"})
    assert decision.ready is True
    assert decision.args_result.args == {"query": "jazz"}
    assert "extra" not in decision.args_result.args


def test_validate_structured_repair_rejects_unknown_intent() -> None:
    decision = validate_structured_repair(intent_id="nope", args={"query": "x"})
    assert decision.ready is False


def test_openai_phrase_knowledge() -> None:
    client = httpx.Client(transport=httpx.MockTransport(_handler))
    port = OpenAICompatLlmPort(
        model_id="gpt-4o-mini",
        api_key="sk-test",
        base_url="https://example.test/v1",
        client=client,
    )
    args = ArgsResult(
        intent_id="live_data",
        cara_action="knowledge.live_data",
        args={"query": "Prime Minister of India"},
        missing_required=(),
        rule_strength=0.9,
    )
    text = port.phrase_knowledge(
        "Who is the Prime Minister of India?",
        _prediction("live_data"),
        args,
    )
    assert "short answer" in text.lower()
    port.close()


def test_build_llm_port_openai(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("LLM_PORT", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    env = tmp_path / ".env"
    env.write_text(
        "\n".join(
            [
                "EMBEDDER=hf",
                "EMBEDDING_MODEL=fake-mini",
                "COMPARISON_METHOD=cosine_distance",
                "OPENAI_BASE_URL=https://api.openai.com/v1",
                "OPENAI_API_KEY=sk-test",
                f"INTENTS_PATH={tmp_path / 'i.yaml'}",
                f"SENTENCES_PATH={tmp_path / 's.txt'}",
                f"ARTIFACTS_DIR={tmp_path / 'a'}",
                f"RESULTS_DIR={tmp_path / 'r'}",
                "VERIFY_HF=0",
                "LLM_PORT=openai_compat",
                "LLM_MODEL=gpt-4o-mini",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    (tmp_path / "i.yaml").write_text("version: 1\nintents: {}\n", encoding="utf-8")
    (tmp_path / "s.txt").write_text("x\n", encoding="utf-8")
    settings = Settings.load(env)
    port = build_llm_port(settings)
    assert isinstance(port, OpenAICompatLlmPort)
