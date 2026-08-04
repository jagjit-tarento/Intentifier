"""User-facing response helpers (INIT-007 W5)."""

from __future__ import annotations

import json
from collections.abc import Sequence


def format_direct_response(cara_action: str, args: dict[str, str]) -> str:
    """Deterministic template for route=direct (no LlmPort)."""
    args_json = json.dumps(args, separators=(",", ":"), sort_keys=True)
    return f"Invoked {cara_action} with {args_json}"


def format_ask_message(
    missing_required: Sequence[str],
    place_candidates: Sequence[str] | None = None,
) -> str:
    names = ";".join(missing_required)
    base = f"Missing required: {names}"
    if place_candidates:
        opts = "; ".join(place_candidates)
        return f"{base} — did you mean: {opts}?"
    return base


def format_ask_merge_stop(missing_required: Sequence[str]) -> str:
    """Clarify/stop after the one allowed ask-merge follow-up (INIT-010 W5)."""
    names = ";".join(missing_required)
    return f"Still missing after follow-up: {names} — please rephrase from the start"


def format_abstain_message() -> str:
    """Fixed clarifying copy for route=abstain (INIT-008 W4)."""
    return "Weak match — please rephrase"


def format_knowledge_phrase(intent_id: str, args: dict[str, str], text: str) -> str:
    """Deterministic Fake knowledge reply (INIT-008 W5) — no ToolPort."""
    query = args.get("query") or text.strip()
    return f"Knowledge ({intent_id}): {query}"


def format_phrase(cara_action: str, args: dict[str, str], tool_result: dict) -> str:
    """Deterministic FakeLlmPort.phrase after tool on llm-ready path."""
    _ = tool_result
    args_json = json.dumps(args, separators=(",", ":"), sort_keys=True)
    return f"Completed {cara_action} with {args_json}"
