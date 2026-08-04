"""INIT-012 W4 encoder promote-default gate math."""

from __future__ import annotations

from intentifier.eval.encoder_promote import (
    DECISION_PROMOTE,
    DECISION_REMAIN,
    DECISION_SKIPPED,
    LATENCY_MEAN_MULT,
    OPEN_PLACE_INTENT_HOLD,
    RSS_BUDGET_MIB,
    decide_encoder_default,
    open_place_intent_floor,
)


def _suite(
    *,
    en_intent: float = 0.95,
    en_cap: float = 0.96,
    in_intent: float = 0.85,
    in_cap: float = 0.90,
    open_place: float = 0.933,
    mean_ms: float = 100.0,
    p95_ms: float = 150.0,
) -> dict:
    return {
        "en_intent_top1": en_intent,
        "en_capability_top1": en_cap,
        "in_intent_top1": in_intent,
        "in_capability_top1": in_cap,
        "open_place_intent_top1": open_place,
        "embed_ms_mean": mean_ms,
        "embed_ms_p95": p95_ms,
    }


def test_open_place_floor_uses_min_of_hold_and_minilm() -> None:
    assert open_place_intent_floor(1.0) == OPEN_PLACE_INTENT_HOLD
    assert open_place_intent_floor(0.80) == 0.80


def test_skipped_when_candidate_unavailable() -> None:
    decision, reason = decide_encoder_default(
        candidate_available=False,
        baseline=_suite(),
        candidate=None,
    )
    assert decision == DECISION_SKIPPED
    assert "skipped" in reason.lower()


def test_skipped_when_incomplete() -> None:
    decision, _ = decide_encoder_default(
        candidate_available=True,
        baseline=_suite(),
        candidate=None,
    )
    assert decision == DECISION_SKIPPED


def test_remain_when_en_floors_fail() -> None:
    decision, reason = decide_encoder_default(
        candidate_available=True,
        baseline=_suite(),
        candidate=_suite(en_intent=0.85, en_cap=0.96),
    )
    assert decision == DECISION_REMAIN
    assert "EN floors failed" in reason
    assert "latency/RSS unused" in reason


def test_remain_when_in_floors_fail() -> None:
    decision, reason = decide_encoder_default(
        candidate_available=True,
        baseline=_suite(),
        candidate=_suite(in_intent=0.70),
    )
    assert decision == DECISION_REMAIN
    assert "IN floors failed" in reason


def test_remain_when_open_place_hold_fails() -> None:
    decision, reason = decide_encoder_default(
        candidate_available=True,
        baseline=_suite(open_place=0.933),
        candidate=_suite(open_place=0.80),
    )
    assert decision == DECISION_REMAIN
    assert "open-place hold failed" in reason


def test_remain_when_latency_fails() -> None:
    decision, reason = decide_encoder_default(
        candidate_available=True,
        baseline=_suite(mean_ms=100.0, p95_ms=150.0),
        candidate=_suite(mean_ms=100.0 * LATENCY_MEAN_MULT + 1.0, p95_ms=150.0),
    )
    assert decision == DECISION_REMAIN
    assert "latency gate failed" in reason
    assert "RSS unused" in reason


def test_remain_when_rss_over_budget() -> None:
    decision, reason = decide_encoder_default(
        candidate_available=True,
        baseline=_suite(),
        candidate=_suite(mean_ms=100.0, p95_ms=140.0),
        peak_rss_mib=RSS_BUDGET_MIB + 10.0,
    )
    assert decision == DECISION_REMAIN
    assert "peak RSS" in reason


def test_promote_when_gates_pass() -> None:
    decision, reason = decide_encoder_default(
        candidate_available=True,
        baseline=_suite(mean_ms=200.0, p95_ms=270.0, open_place=0.933),
        candidate=_suite(mean_ms=250.0, p95_ms=300.0, open_place=0.933),
        peak_rss_mib=400.0,
    )
    assert decision == DECISION_PROMOTE
    assert "EN " in reason
    assert "within budget" in reason
