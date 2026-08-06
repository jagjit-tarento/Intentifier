"""INIT-012 W5 structured `{intent, args}` repair validation."""

from __future__ import annotations

from pathlib import Path

from intentifier.args.types import ArgsResult
from intentifier.classify import Prediction
from intentifier.config import Settings
from intentifier.llm import FakeLlmPort
from intentifier.llm.repair import prediction_after_repair, validate_structured_repair
from intentifier.pipeline import route_from_prediction
from intentifier.route import ROUTE_ASK, ROUTE_LLM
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
) -> Prediction:
    return Prediction(
        capability_id=capability_id,
        capability_distance=0.05,
        capability_top_k=[(capability_id, 0.05)],
        intent_id=intent_id,
        distance=0.05,
        top_k=[(intent_id, 0.05)],
        embed_ms=0.0,
        classify_ms=0.0,
        total_ms=0.0,
    )


def test_validate_structured_repair_music_query() -> None:
    decision = validate_structured_repair(
        intent_id="music_play",
        args={"query": "Believer", "extra": "nope"},
    )
    assert decision.ready is True
    assert decision.args_result.intent_id == "music_play"
    assert decision.args_result.args == {"query": "Believer"}
    assert decision.args_result.cara_action == "media.play"


def test_validate_structured_repair_unknown_intent_asks() -> None:
    decision = validate_structured_repair(intent_id="not_a_real_intent", args={"query": "x"})
    assert decision.ready is False


def test_validate_structured_repair_ambiguous_place_asks() -> None:
    decision = validate_structured_repair(
        intent_id="places_search_text",
        args={"query": "Gandhi Nagar"},
    )
    assert decision.ready is False
    assert decision.args_result.place_candidates
    assert decision.args_result.missing_required


def test_fake_scripted_play_believer() -> None:
    port = FakeLlmPort()
    args = ArgsResult(
        intent_id="music_play",
        cara_action="media.play",
        args={},
        missing_required=("track", "query"),
        rule_strength=0.3,
    )
    repair = port.repair_or_decide("Play Believer", _prediction(intent_id="music_play"), args)
    assert repair.ready is True
    assert repair.args_result.args.get("query") == "Believer"


def test_fake_scripted_whitefield_intent_rewrite() -> None:
    port = FakeLlmPort()
    args = ArgsResult(
        intent_id="navigate_direct",
        cara_action="navigation.navigate",
        args={},
        missing_required=("destination",),
        rule_strength=0.3,
    )
    repair = port.repair_or_decide(
        "where is Whitefield?",
        _prediction(intent_id="navigate_direct"),
        args,
    )
    assert repair.ready is True
    assert repair.args_result.intent_id == "places_search_text"
    assert repair.args_result.args.get("query") == "Whitefield"


def test_pipeline_place_candidates_ask_skips_llm(tmp_path: Path) -> None:
    settings = _settings(tmp_path)
    args = ArgsResult(
        intent_id="places_search_text",
        cara_action="places.search_text",
        args={},
        missing_required=("query",),
        rule_strength=0.3,
        place_candidates=("Gandhi Nagar, Bengaluru", "Gandhi Nagar, Delhi"),
    )
    fake_llm = FakeLlmPort()
    fake_tool = FakeToolPort()
    decision = route_from_prediction(
        "where is Gandhi Nagar?",
        _prediction(intent_id="places_search_text", capability_id="places"),
        args,
        settings,
        tool_port=fake_tool,
        llm_port=fake_llm,
    )
    assert decision.route == ROUTE_ASK
    assert decision.llm_used is False
    assert fake_llm.repair_call_count == 0
    assert fake_tool.call_count == 0


def test_pipeline_scripted_repair_updates_prediction(tmp_path: Path) -> None:
    settings = _settings(tmp_path)
    args = ArgsResult(
        intent_id="navigate_direct",
        cara_action="navigation.navigate",
        args={},
        missing_required=("destination",),
        rule_strength=0.3,
    )
    fake_llm = FakeLlmPort()
    fake_tool = FakeToolPort()
    decision = route_from_prediction(
        "where is Whitefield?",
        _prediction(intent_id="navigate_direct"),
        args,
        settings,
        tool_port=fake_tool,
        llm_port=fake_llm,
    )
    assert decision.route == ROUTE_LLM
    assert decision.prediction.intent_id == "places_search_text"
    assert decision.args_result.intent_id == "places_search_text"
    assert decision.llm_used is True
    assert fake_tool.call_count == 1


def test_prediction_after_repair_updates_capability() -> None:
    pred = _prediction(intent_id="navigate_direct", capability_id="navigation")
    updated = prediction_after_repair(pred, "places_search_text")
    assert updated.intent_id == "places_search_text"
    assert updated.capability_id == "places"
