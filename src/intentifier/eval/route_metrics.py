"""Route-class mapping and S5/S6 helpers (INIT-008 W4)."""

from __future__ import annotations

from collections.abc import Sequence

from intentifier.route import ROUTE_ABSTAIN, ROUTE_ASK, ROUTE_DIRECT, ROUTE_LLM

# contracts §5f gold tokens ↔ runtime route
_RUNTIME_TO_CLASS = {
    ROUTE_DIRECT: "direct",
    ROUTE_LLM: "llm_tool",
    ROUTE_ASK: "ask",
    ROUTE_ABSTAIN: "abstain",
}
_CLASS_TO_RUNTIME = {
    "direct": ROUTE_DIRECT,
    "llm_tool": ROUTE_LLM,
    "llm": ROUTE_LLM,
    "ask": ROUTE_ASK,
    "abstain": ROUTE_ABSTAIN,
}


def runtime_route_to_class(route: str) -> str:
    """Map runtime route string to suite ``route_class`` gold token."""
    return _RUNTIME_TO_CLASS.get(route, route)


def gold_route_class_to_runtime(route_class: str) -> str:
    """Map suite gold ``route_class`` to runtime route (``llm_tool`` → ``llm``)."""
    key = route_class.strip().lower()
    if key not in _CLASS_TO_RUNTIME:
        raise ValueError(f"unknown route_class gold token: {route_class!r}")
    return _CLASS_TO_RUNTIME[key]


def wrong_tool_rate(
    *,
    gold_route_classes: Sequence[str],
    predicted_intents: Sequence[str],
    gold_intents: Sequence[str],
    tool_invoked: Sequence[bool],
) -> float:
    """Fraction of labeled rows that are wrong-tool events.

    Wrong-tool: tool fired when gold ``route_class=abstain``, or tool fired with
    predicted intent ≠ gold intent when gold is ``direct``.
    Rows with empty gold ``route_class`` are skipped (not in denominator).
    """
    if not (
        len(gold_route_classes) == len(predicted_intents) == len(gold_intents) == len(tool_invoked)
    ):
        raise ValueError("wrong_tool_rate length mismatch")
    labeled = 0
    bad = 0
    for gold_rc, pred_i, gold_i, tool in zip(
        gold_route_classes, predicted_intents, gold_intents, tool_invoked, strict=True
    ):
        rc = gold_rc.strip().lower()
        if not rc or rc in {"-", "na", "n/a", "none"}:
            continue
        labeled += 1
        if rc == "abstain" and tool:
            bad += 1
        elif rc == "direct" and tool and pred_i != gold_i:
            bad += 1
    if labeled == 0:
        return 0.0
    return bad / labeled


def direct_rate(routes: Sequence[str]) -> float:
    """Fraction of routes equal to ``direct``."""
    if not routes:
        raise ValueError("empty routes")
    return sum(1 for r in routes if r == ROUTE_DIRECT) / len(routes)
