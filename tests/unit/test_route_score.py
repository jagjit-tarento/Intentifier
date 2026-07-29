"""Unit tests for engineered confidence + route choice (INIT-007 W3; INIT-008 W4)."""

from __future__ import annotations

import math

import pytest

from intentifier.args.types import ArgsResult
from intentifier.classify import Prediction
from intentifier.route.score import (
    MARGIN_SOFT_CAP,
    ROUTE_ABSTAIN,
    ROUTE_DIRECT,
    ROUTE_LLM,
    choose_route,
    extract_confidence,
    margin_from_top_k,
    norm_margin,
)


def _prediction(
    *,
    intent_top_k: list[tuple[str, float]],
    capability_top_k: list[tuple[str, float]] | None = None,
) -> Prediction:
    cap = capability_top_k or [("navigation", 0.05), ("media", 0.30)]
    return Prediction(
        capability_id=cap[0][0],
        capability_distance=cap[0][1],
        capability_top_k=cap,
        intent_id=intent_top_k[0][0],
        distance=intent_top_k[0][1],
        top_k=intent_top_k,
        embed_ms=0.0,
        classify_ms=0.0,
        total_ms=0.0,
    )


def _args(
    *,
    missing: tuple[str, ...] = (),
    rule_strength: float = 0.9,
) -> ArgsResult:
    return ArgsResult(
        intent_id="distance",
        cara_action="navigation.distance",
        args={"destination": "Mysore"} if not missing else {},
        missing_required=missing,
        rule_strength=rule_strength,
    )


def test_margin_from_top_k_pair() -> None:
    assert margin_from_top_k([("a", 0.1), ("b", 0.3)]) == pytest.approx(0.2)


def test_margin_from_top_k_single_is_inf() -> None:
    assert math.isinf(margin_from_top_k([("a", 0.1)]))


def test_norm_margin_cap_and_inf() -> None:
    assert norm_margin(MARGIN_SOFT_CAP) == 1.0
    assert norm_margin(MARGIN_SOFT_CAP / 2) == 0.5
    assert norm_margin(math.inf) == 1.0
    assert norm_margin(0.0) == 0.0


def test_extract_confidence_weights() -> None:
    # intent margin 0.20 → 1.0; cap margin 0.20 → 1.0; strength 1.0 + boost → 1.0
    pred = _prediction(
        intent_top_k=[("distance", 0.05), ("eta", 0.25)],
        capability_top_k=[("navigation", 0.05), ("media", 0.25)],
    )
    args = _args(rule_strength=1.0)
    assert extract_confidence(pred, args) == pytest.approx(1.0)
    assert extract_confidence(pred, args, strong_complete_boost=0.0) == pytest.approx(1.0)


def test_strong_complete_boost_applied() -> None:
    pred = _prediction(
        intent_top_k=[("distance", 0.05), ("eta", 0.25)],
        capability_top_k=[("navigation", 0.05), ("media", 0.25)],
    )
    args = _args(rule_strength=0.9)
    # base 0.96; +0.15 → clamp 1.0
    assert extract_confidence(pred, args, strong_complete_boost=0.0) == pytest.approx(0.96)
    assert extract_confidence(pred, args, strong_complete_boost=0.15) == pytest.approx(1.0)


def test_boost_skipped_when_incomplete() -> None:
    pred = _prediction(
        intent_top_k=[("distance", 0.05), ("eta", 0.25)],
        capability_top_k=[("navigation", 0.05), ("media", 0.25)],
    )
    args = _args(missing=("destination",), rule_strength=0.9)
    assert extract_confidence(pred, args, strong_complete_boost=0.15) == pytest.approx(0.96)


def test_incomplete_never_direct_even_if_high_score() -> None:
    pred = _prediction(
        intent_top_k=[("distance", 0.05), ("eta", 0.25)],
        capability_top_k=[("navigation", 0.05), ("media", 0.25)],
    )
    args = _args(missing=("destination",), rule_strength=1.0)
    assert choose_route(pred, args) == ROUTE_LLM


def test_high_complete_routes_direct() -> None:
    pred = _prediction(
        intent_top_k=[("distance", 0.05), ("eta", 0.25)],
        capability_top_k=[("navigation", 0.05), ("media", 0.25)],
    )
    args = _args(rule_strength=0.9)
    assert extract_confidence(pred, args) == pytest.approx(1.0)
    assert choose_route(pred, args) == ROUTE_DIRECT


def test_boost_can_flip_llm_to_direct() -> None:
    # margins OK (0.12); base score 0.72 < 0.75; +boost → direct
    pred = _prediction(
        intent_top_k=[("distance", 0.10), ("eta", 0.22)],
        capability_top_k=[("navigation", 0.10), ("media", 0.22)],
    )
    args = _args(rule_strength=0.9)
    base = extract_confidence(pred, args, strong_complete_boost=0.0)
    boosted = extract_confidence(pred, args, strong_complete_boost=0.15)
    assert base < 0.75 <= boosted
    assert choose_route(pred, args, strong_complete_boost=0.0) == ROUTE_LLM
    assert choose_route(pred, args, strong_complete_boost=0.15) == ROUTE_DIRECT


def test_low_score_routes_llm() -> None:
    pred = _prediction(
        intent_top_k=[("distance", 0.10), ("eta", 0.11)],  # margin 0.01 → norm 0.05
        capability_top_k=[("navigation", 0.10), ("media", 0.11)],
    )
    args = _args(rule_strength=0.3)
    score = extract_confidence(pred, args)
    assert score < 0.75
    # margins fail but d1=0.10 ≤ abstain max → llm not abstain
    assert choose_route(pred, args) == ROUTE_LLM


def test_margin_floor_blocks_direct() -> None:
    pred = _prediction(
        intent_top_k=[("distance", 0.10), ("eta", 0.12)],  # margin 0.02 < 0.05
        capability_top_k=[("navigation", 0.05), ("media", 0.25)],
    )
    args = _args(rule_strength=1.0)
    assert choose_route(pred, args) == ROUTE_LLM


def test_weak_margin_high_distance_abstains() -> None:
    pred = _prediction(
        intent_top_k=[("distance", 0.60), ("eta", 0.61)],  # margin 0.01; d1=0.60
        capability_top_k=[("navigation", 0.60), ("media", 0.61)],
    )
    args = _args(rule_strength=0.9)
    assert choose_route(pred, args) == ROUTE_ABSTAIN


def test_single_top_k_max_margin_can_direct() -> None:
    pred = _prediction(
        intent_top_k=[("distance", 0.05)],
        capability_top_k=[("navigation", 0.05)],
    )
    args = _args(rule_strength=0.9)
    assert norm_margin(margin_from_top_k(pred.top_k)) == 1.0
    assert choose_route(pred, args) == ROUTE_DIRECT
