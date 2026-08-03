"""INIT-010 W6 promote-default gate math."""

from __future__ import annotations

from intentifier.eval.extract_promote import (
    DECISION_PROMOTE,
    DECISION_REMAIN,
    DECISION_SKIPPED,
    P95_BUDGET_MS,
    decide_extract_default,
)


def _slice(
    *,
    completeness: float,
    false_complete: float = 0.0,
    exact: float = 1.0,
    p95: float = 1.0,
):
    return {
        "completeness_rate": completeness,
        "false_complete_rate": false_complete,
        "exact_rate": exact,
        "extract_ms_p95": p95,
    }


def test_skipped_without_hybrid() -> None:
    decision, reason = decide_extract_default(
        hybrid_available=False,
        regex_asr_overall=_slice(completeness=0.7),
        hybrid_asr_overall=None,
        hybrid_clean_strong_rule=None,
    )
    assert decision == DECISION_SKIPPED
    assert "skipped" in reason.lower()


def test_remain_when_completeness_worse() -> None:
    decision, reason = decide_extract_default(
        hybrid_available=True,
        regex_asr_overall=_slice(completeness=0.80),
        hybrid_asr_overall=_slice(completeness=0.74, p95=5.0),
        hybrid_clean_strong_rule=_slice(completeness=1.0, exact=1.0),
    )
    assert decision == DECISION_REMAIN
    assert "quality gate failed" in reason
    assert "latency/RSS unused" in reason


def test_remain_when_false_complete_worse() -> None:
    decision, _ = decide_extract_default(
        hybrid_available=True,
        regex_asr_overall=_slice(completeness=0.80, false_complete=0.0),
        hybrid_asr_overall=_slice(completeness=0.80, false_complete=0.1, p95=5.0),
        hybrid_clean_strong_rule=_slice(completeness=1.0, exact=1.0),
    )
    assert decision == DECISION_REMAIN


def test_remain_when_strong_rule_regresses() -> None:
    decision, reason = decide_extract_default(
        hybrid_available=True,
        regex_asr_overall=_slice(completeness=0.80),
        hybrid_asr_overall=_slice(completeness=0.85, p95=5.0),
        hybrid_clean_strong_rule=_slice(completeness=1.0, exact=0.98),
    )
    assert decision == DECISION_REMAIN
    assert "strong-rule" in reason


def test_remain_when_p95_over_budget() -> None:
    decision, reason = decide_extract_default(
        hybrid_available=True,
        regex_asr_overall=_slice(completeness=0.80),
        hybrid_asr_overall=_slice(completeness=0.85, p95=P95_BUDGET_MS + 1.0),
        hybrid_clean_strong_rule=_slice(completeness=1.0, exact=1.0),
    )
    assert decision == DECISION_REMAIN
    assert "p95" in reason


def test_promote_when_gates_pass() -> None:
    decision, reason = decide_extract_default(
        hybrid_available=True,
        regex_asr_overall=_slice(completeness=0.74, false_complete=0.0),
        hybrid_asr_overall=_slice(completeness=0.80, false_complete=0.0, p95=10.0),
        hybrid_clean_strong_rule=_slice(completeness=1.0, exact=1.0),
        peak_rss_mib=200.0,
    )
    assert decision == DECISION_PROMOTE
    assert "ASR completeness" in reason
