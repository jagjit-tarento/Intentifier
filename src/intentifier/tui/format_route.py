"""Format RouteDecision fields for TUI display (INIT-007 W5)."""

from __future__ import annotations

from intentifier.route import ROUTE_ABSTAIN, ROUTE_ASK, ROUTE_LLM, RouteDecision


def format_route_display(decision: RouteDecision) -> tuple[str, str, str, str]:
    """Return Static lines for confidence, route, outcome, response."""
    confidence_line = f"extract_confidence: {decision.extract_confidence}"
    route_line = f"route: {decision.route}"
    if decision.tool_result is not None:
        outcome = "tool"
    elif decision.route == ROUTE_ASK:
        outcome = "ask"
    elif decision.route == ROUTE_ABSTAIN:
        outcome = "abstain"
    elif decision.route == ROUTE_LLM:
        outcome = "llm"
    else:
        outcome = "none"
    outcome_line = f"outcome: {outcome}"
    response = decision.response_text if decision.response_text else "(none)"
    response_line = f"response: {response}"
    return confidence_line, route_line, outcome_line, response_line
