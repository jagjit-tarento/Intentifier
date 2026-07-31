"""classify_and_route + ToolPort / LlmPort fixtures (INIT-007 W3–W5)."""

from __future__ import annotations

from pathlib import Path

import pytest

from intentifier.args.types import ArgsResult
from intentifier.classify import Prediction
from intentifier.config import Settings
from intentifier.llm import FakeLlmPort
from intentifier.pipeline import classify_and_route
from intentifier.response import format_abstain_message, format_direct_response, format_phrase
from intentifier.route import ROUTE_ABSTAIN, ROUTE_ASK, ROUTE_DIRECT, ROUTE_LLM
from intentifier.tools import FakeToolPort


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


def _prediction(
    *,
    intent_id: str = "distance",
    capability_id: str = "navigation",
    intent_top_k: list[tuple[str, float]] | None = None,
    capability_top_k: list[tuple[str, float]] | None = None,
) -> Prediction:
    intent_top = intent_top_k or [(intent_id, 0.05), ("eta", 0.25)]
    cap_top = capability_top_k or [(capability_id, 0.05), ("media", 0.25)]
    return Prediction(
        capability_id=capability_id,
        capability_distance=cap_top[0][1],
        capability_top_k=cap_top,
        intent_id=intent_id,
        distance=intent_top[0][1],
        top_k=intent_top,
        embed_ms=0.0,
        classify_ms=0.0,
        total_ms=0.0,
    )


def test_classify_and_route_high_direct(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    settings = _settings(tmp_path)
    monkeypatch.setattr(
        "intentifier.pipeline.classify",
        lambda text, **kwargs: _prediction(),
    )
    fake_tool = FakeToolPort()
    fake_llm = FakeLlmPort()
    decision = classify_and_route(
        "How far is Mysore?", settings, tool_port=fake_tool, llm_port=fake_llm
    )
    assert decision.prediction.intent_id == "distance"
    assert decision.args_result.missing_required == ()
    assert decision.args_result.rule_strength >= 0.9
    assert decision.extract_confidence >= 0.75
    assert decision.route == ROUTE_DIRECT
    assert fake_tool.call_count == 1
    assert fake_llm.repair_call_count == 0
    assert fake_tool.calls[0][0] == "navigation.distance"
    assert decision.tool_result == {
        "ok": True,
        "cara_action": "navigation.distance",
        "args": {"destination": "Mysore"},
    }
    assert decision.response_text == format_direct_response(
        "navigation.distance", {"destination": "Mysore"}
    )
    assert decision.llm_used is False


def test_classify_and_route_incomplete_ask(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    settings = _settings(tmp_path)
    monkeypatch.setattr(
        "intentifier.pipeline.classify",
        lambda text, **kwargs: _prediction(intent_id="music_play", capability_id="media"),
    )
    fake_tool = FakeToolPort()
    fake_llm = FakeLlmPort()
    # Bare "Play" — xor track/query both missing
    decision = classify_and_route("Play", settings, tool_port=fake_tool, llm_port=fake_llm)
    assert decision.args_result.missing_required == ("track", "query")
    assert decision.route == ROUTE_ASK
    assert fake_tool.call_count == 0
    assert fake_llm.repair_call_count == 1
    assert decision.tool_result is None
    assert decision.llm_used is True
    assert decision.response_text == "Missing required: track;query"


def test_classify_and_route_abstain(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    settings = _settings(tmp_path)
    monkeypatch.setattr(
        "intentifier.pipeline.classify",
        lambda text, **kwargs: _prediction(
            intent_id="out_of_scope",
            capability_id="unsupported",
            intent_top_k=[("out_of_scope", 0.60), ("live_data", 0.61)],
            capability_top_k=[("unsupported", 0.60), ("knowledge", 0.61)],
        ),
    )

    def _complete_zero_arg(text: str, intent_id: str, *args, **kwargs) -> ArgsResult:
        return ArgsResult(
            intent_id=intent_id,
            cara_action="unsupported.out_of_scope",
            args={},
            missing_required=(),
            rule_strength=1.0,
        )

    monkeypatch.setattr("intentifier.pipeline.extract_args", _complete_zero_arg)
    fake_tool = FakeToolPort()
    fake_llm = FakeLlmPort()
    decision = classify_and_route(
        "I want to buy some fruit", settings, tool_port=fake_tool, llm_port=fake_llm
    )
    assert decision.route == ROUTE_ABSTAIN
    assert fake_tool.call_count == 0
    assert fake_llm.repair_call_count == 0
    assert decision.tool_result is None
    assert decision.llm_used is False
    assert decision.response_text == format_abstain_message()


def test_classify_and_route_low_llm_then_tool(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    settings = _settings(tmp_path)
    monkeypatch.setattr(
        "intentifier.pipeline.classify",
        lambda text, **kwargs: _prediction(
            intent_top_k=[("distance", 0.10), ("eta", 0.11)],
            capability_top_k=[("navigation", 0.10), ("media", 0.11)],
        ),
    )

    def _weak_extract(text: str, intent_id: str, *args, **kwargs) -> ArgsResult:
        return ArgsResult(
            intent_id=intent_id,
            cara_action="navigation.distance",
            args={"destination": "Mysore"},
            missing_required=(),
            rule_strength=0.3,
        )

    monkeypatch.setattr("intentifier.pipeline.extract_args", _weak_extract)
    fake_tool = FakeToolPort()
    fake_llm = FakeLlmPort()
    decision = classify_and_route(
        "How far is Mysore?", settings, tool_port=fake_tool, llm_port=fake_llm
    )
    assert decision.args_result.missing_required == ()
    assert decision.extract_confidence < 0.75
    assert decision.route == ROUTE_LLM
    assert fake_llm.repair_call_count == 1
    assert fake_tool.call_count == 1
    assert decision.tool_result is not None
    assert decision.llm_used is True
    assert decision.response_text == format_phrase(
        "navigation.distance",
        {"destination": "Mysore"},
        decision.tool_result,
    )


def test_classify_and_route_knowledge_no_tool(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    settings = _settings(tmp_path)
    monkeypatch.setattr(
        "intentifier.pipeline.classify",
        lambda text, **kwargs: _prediction(
            intent_id="live_data",
            capability_id="knowledge",
            intent_top_k=[("live_data", 0.05), ("trivia", 0.25)],
            capability_top_k=[("knowledge", 0.05), ("media", 0.25)],
        ),
    )
    monkeypatch.setattr(
        "intentifier.pipeline.extract_args",
        lambda text, intent_id, *args, **kwargs: ArgsResult(
            intent_id=intent_id,
            cara_action="knowledge.live_data",
            args={"query": "Prime Minister of India"},
            missing_required=(),
            rule_strength=0.9,
        ),
    )
    fake_tool = FakeToolPort()
    fake_llm = FakeLlmPort()
    decision = classify_and_route(
        "Who is the Prime Minister of India?",
        settings,
        tool_port=fake_tool,
        llm_port=fake_llm,
    )
    assert decision.route == ROUTE_LLM
    assert fake_tool.call_count == 0
    assert fake_llm.knowledge_call_count == 1
    assert decision.tool_result is None
    assert decision.llm_used is True
    assert "Knowledge (live_data)" in decision.response_text
