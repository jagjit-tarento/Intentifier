"""Ask-merge sticky extract + cap/stop (INIT-010 W5)."""

from __future__ import annotations

from pathlib import Path

import pytest

from intentifier.args.types import ArgsResult
from intentifier.ask_merge import (
    args_result_from_filled,
    continue_ask_merge,
    merge_nonempty,
    sticky_merge_extract,
)
from intentifier.classify import Prediction
from intentifier.config import Settings
from intentifier.llm import FakeLlmPort
from intentifier.pipeline import classify_and_route, continue_ask_merge_and_log
from intentifier.response import format_ask_merge_stop, format_direct_response
from intentifier.route import ROUTE_ASK, ROUTE_DIRECT, RouteDecision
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
    (tmp_path / "results").mkdir(parents=True, exist_ok=True)
    return Settings.load(env)


def _prediction(
    *,
    intent_id: str,
    capability_id: str,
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


def test_merge_nonempty_keeps_prior_and_overwrites() -> None:
    assert merge_nonempty({"a": "1", "b": "2"}, {"b": "9", "c": "3"}) == {
        "a": "1",
        "b": "9",
        "c": "3",
    }
    assert merge_nonempty({"a": "1"}, {"a": "", "b": "2"}) == {"a": "1", "b": "2"}


def test_sticky_merge_followup_fills_without_concat() -> None:
    # Follow-up alone extracts track ("play …").
    merged = sticky_merge_extract(
        "Play",
        "play Bohemian Rhapsody",
        "music_play",
        {},
    )
    assert merged.args.get("track") == "Bohemian Rhapsody"
    assert merged.missing_required == ()


def test_sticky_merge_concat_fallback_for_bare_contact() -> None:
    # Bare "Mom" does not extract; concat "Call Mom" does (merge C).
    merged = sticky_merge_extract("Call", "Mom", "make_call", {})
    assert merged.args.get("contact") == "Mom"
    assert merged.missing_required == ()


def test_continue_ask_merge_completes_direct(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    settings = _settings(tmp_path)
    monkeypatch.setattr(
        "intentifier.pipeline.classify",
        lambda text, **kwargs: _prediction(
            intent_id="make_call",
            capability_id="communication",
            intent_top_k=[("make_call", 0.05), ("send_sms", 0.25)],
            capability_top_k=[("communication", 0.05), ("media", 0.25)],
        ),
    )
    classify_calls: list[str] = []

    def _counting_classify(text: str, **kwargs):
        classify_calls.append(text)
        return _prediction(
            intent_id="make_call",
            capability_id="communication",
            intent_top_k=[("make_call", 0.05), ("send_sms", 0.25)],
            capability_top_k=[("communication", 0.05), ("media", 0.25)],
        )

    monkeypatch.setattr("intentifier.pipeline.classify", _counting_classify)

    fake_tool = FakeToolPort()
    fake_llm = FakeLlmPort()
    prior = classify_and_route("Call", settings, tool_port=fake_tool, llm_port=fake_llm)
    assert prior.route == ROUTE_ASK
    assert prior.args_result.missing_required == ("contact",)
    assert len(classify_calls) == 1

    decision = continue_ask_merge(
        prior,
        "Call",
        "Mom",
        settings,
        tool_port=fake_tool,
        llm_port=fake_llm,
    )
    assert len(classify_calls) == 1  # sticky — no re-classify
    assert decision.prediction.intent_id == "make_call"
    assert decision.args_result.args.get("contact") == "Mom"
    assert decision.args_result.missing_required == ()
    assert decision.route == ROUTE_DIRECT
    assert decision.tool_result is not None
    assert decision.response_text == format_direct_response(
        "communication.call", {"contact": "Mom"}
    )


def test_continue_ask_merge_stop_when_still_missing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    settings = _settings(tmp_path)
    prediction = _prediction(
        intent_id="make_call",
        capability_id="communication",
        intent_top_k=[("make_call", 0.05), ("send_sms", 0.25)],
        capability_top_k=[("communication", 0.05), ("media", 0.25)],
    )
    prior = RouteDecision(
        prediction=prediction,
        args_result=ArgsResult(
            intent_id="make_call",
            cara_action="communication.call",
            args={},
            missing_required=("contact",),
            rule_strength=0.5,
        ),
        extract_confidence=0.4,
        route=ROUTE_ASK,
        tool_result=None,
        response_text="Missing required: contact",
        llm_used=True,
    )
    incomplete = ArgsResult(
        intent_id="make_call",
        cara_action="communication.call",
        args={},
        missing_required=("contact",),
        rule_strength=0.5,
    )
    monkeypatch.setattr(
        "intentifier.ask_merge.sticky_merge_extract",
        lambda *args, **kwargs: incomplete,
    )
    fake_tool = FakeToolPort()
    fake_llm = FakeLlmPort()
    decision = continue_ask_merge(
        prior,
        "Call",
        "umm",
        settings,
        tool_port=fake_tool,
        llm_port=fake_llm,
    )
    assert decision.route == ROUTE_ASK
    assert decision.tool_result is None
    assert decision.args_result.missing_required == ("contact",)
    assert decision.response_text == format_ask_merge_stop(("contact",))
    assert "Still missing after follow-up" in decision.response_text
    assert fake_tool.call_count == 0


def test_continue_ask_merge_and_log_second_tsv_row(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    settings = _settings(tmp_path)
    monkeypatch.setattr(
        "intentifier.pipeline.classify",
        lambda text, **kwargs: _prediction(
            intent_id="make_call",
            capability_id="communication",
            intent_top_k=[("make_call", 0.05), ("send_sms", 0.25)],
            capability_top_k=[("communication", 0.05), ("media", 0.25)],
        ),
    )
    fake_tool = FakeToolPort()
    fake_llm = FakeLlmPort()
    prior = classify_and_route("Call", settings, tool_port=fake_tool, llm_port=fake_llm)
    assert prior.route == ROUTE_ASK

    decision = continue_ask_merge_and_log(
        prior,
        "Call",
        "Mom",
        "type",
        settings,
        tool_port=fake_tool,
        llm_port=fake_llm,
    )
    assert decision.route == ROUTE_DIRECT
    rows = (tmp_path / "results" / "runs.tsv").read_text(encoding="utf-8").splitlines()
    assert len(rows) == 2  # header + follow-up only (prior not logged here)
    assert "\ttype\t" in rows[1]
    assert "\tMom\t" in rows[1]
    assert "\tdirect\t" in rows[1]


def test_args_result_from_filled_applies_constraints() -> None:
    result = args_result_from_filled("make_call", {"contact": "Dad"})
    assert result.cara_action
    assert result.args["contact"] == "Dad"
    assert result.missing_required == ()
