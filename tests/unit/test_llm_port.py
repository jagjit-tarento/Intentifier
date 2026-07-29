"""FakeLlmPort policy (INIT-007 W5 Q1A)."""

from __future__ import annotations

from pathlib import Path

from intentifier.args.types import ArgsResult
from intentifier.classify import Prediction
from intentifier.config import Settings
from intentifier.llm import FakeLlmPort, build_llm_port


def _prediction(intent_id: str = "distance") -> Prediction:
    return Prediction(
        capability_id="navigation",
        capability_distance=0.05,
        capability_top_k=[("navigation", 0.05)],
        intent_id=intent_id,
        distance=0.05,
        top_k=[(intent_id, 0.05)],
        embed_ms=0.0,
        classify_ms=0.0,
        total_ms=0.0,
    )


def test_fake_incomplete_asks() -> None:
    port = FakeLlmPort()
    args = ArgsResult(
        intent_id="music_play",
        cara_action="media.play",
        args={},
        missing_required=("query",),
        rule_strength=0.3,
    )
    repair = port.repair_or_decide("Play a song", _prediction("music_play"), args)
    assert repair.ready is False
    assert repair.ask_message == "Missing required: query"
    assert repair.args_result is args
    assert port.repair_call_count == 1


def test_fake_complete_ready_same_args() -> None:
    port = FakeLlmPort()
    args = ArgsResult(
        intent_id="distance",
        cara_action="navigation.distance",
        args={"destination": "Mysore"},
        missing_required=(),
        rule_strength=0.3,
    )
    repair = port.repair_or_decide("How far is Mysore?", _prediction(), args)
    assert repair.ready is True
    assert repair.ask_message is None
    assert repair.args_result is args
    assert repair.args_result.args == {"destination": "Mysore"}


def test_fake_phrase_deterministic() -> None:
    port = FakeLlmPort()
    text = port.phrase("navigation.distance", {"destination": "Mysore"}, {"ok": True})
    assert text == 'Completed navigation.distance with {"destination":"Mysore"}'
    assert port.phrase_call_count == 1


def test_fake_phrase_knowledge() -> None:
    port = FakeLlmPort()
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
    assert text == "Knowledge (live_data): Prime Minister of India"
    assert port.knowledge_call_count == 1


def test_build_llm_port_fake(tmp_path: Path) -> None:
    env = tmp_path / ".env"
    env.write_text(
        "\n".join(
            [
                "EMBEDDER=hf",
                "EMBEDDING_MODEL=fake-mini",
                "COMPARISON_METHOD=cosine_distance",
                "OPENAI_BASE_URL=https://api.openai.com/v1",
                "OPENAI_API_KEY=",
                f"INTENTS_PATH={tmp_path / 'i.yaml'}",
                f"SENTENCES_PATH={tmp_path / 's.txt'}",
                f"ARTIFACTS_DIR={tmp_path / 'a'}",
                f"RESULTS_DIR={tmp_path / 'r'}",
                "VERIFY_HF=0",
                "LLM_PORT=fake",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    (tmp_path / "i.yaml").write_text("version: 1\nintents: {}\n", encoding="utf-8")
    (tmp_path / "s.txt").write_text("x\n", encoding="utf-8")
    settings = Settings.load(env)
    port = build_llm_port(settings)
    assert isinstance(port, FakeLlmPort)
