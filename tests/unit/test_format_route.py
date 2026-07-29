"""Unit tests for format_route_display (INIT-007 W5)."""

from __future__ import annotations

from intentifier.args import ArgsResult
from intentifier.classify import Prediction
from intentifier.route import RouteDecision
from intentifier.tui.format_route import format_route_display


def _pred() -> Prediction:
    return Prediction(
        capability_id="navigation",
        capability_distance=0.05,
        capability_top_k=[("navigation", 0.05)],
        intent_id="distance",
        distance=0.05,
        top_k=[("distance", 0.05)],
        embed_ms=0.0,
        classify_ms=0.0,
        total_ms=0.0,
    )


def test_format_route_display_tool() -> None:
    decision = RouteDecision(
        prediction=_pred(),
        args_result=ArgsResult(
            intent_id="distance",
            cara_action="navigation.distance",
            args={"destination": "Mysore"},
            missing_required=(),
        ),
        extract_confidence=0.9,
        route="direct",
        tool_result={"ok": True},
        response_text="Invoked x",
        llm_used=False,
    )
    conf, route, outcome, response = format_route_display(decision)
    assert conf == "extract_confidence: 0.9"
    assert route == "route: direct"
    assert outcome == "outcome: tool"
    assert response == "response: Invoked x"


def test_format_route_display_ask() -> None:
    decision = RouteDecision(
        prediction=_pred(),
        args_result=ArgsResult(
            intent_id="music_play",
            cara_action="media.play",
            args={},
            missing_required=("query",),
        ),
        extract_confidence=0.4,
        route="ask",
        tool_result=None,
        response_text="Missing required: query",
        llm_used=True,
    )
    _, route, outcome, response = format_route_display(decision)
    assert route == "route: ask"
    assert outcome == "outcome: ask"
    assert response == "response: Missing required: query"


def test_format_route_display_abstain() -> None:
    decision = RouteDecision(
        prediction=_pred(),
        args_result=ArgsResult(
            intent_id="out_of_scope",
            cara_action="unsupported.out_of_scope",
            args={},
            missing_required=(),
            rule_strength=1.0,
        ),
        extract_confidence=0.5,
        route="abstain",
        tool_result=None,
        response_text="Weak match — please rephrase",
        llm_used=False,
    )
    _, route, outcome, response = format_route_display(decision)
    assert route == "route: abstain"
    assert outcome == "outcome: abstain"
    assert response == "response: Weak match — please rephrase"


def test_format_route_display_llm_knowledge() -> None:
    decision = RouteDecision(
        prediction=_pred(),
        args_result=ArgsResult(
            intent_id="live_data",
            cara_action="knowledge.live_data",
            args={"query": "x"},
            missing_required=(),
        ),
        extract_confidence=0.8,
        route="llm",
        tool_result=None,
        response_text="Knowledge (live_data): x",
        llm_used=True,
    )
    _, route, outcome, _ = format_route_display(decision)
    assert route == "route: llm"
    assert outcome == "outcome: llm"
