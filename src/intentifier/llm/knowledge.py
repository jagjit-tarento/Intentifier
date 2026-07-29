"""Knowledge intents that phrase via LlmPort without ToolPort (INIT-008 W5)."""

from __future__ import annotations

KNOWLEDGE_INTENTS: frozenset[str] = frozenset({"live_data", "trivia"})


def is_knowledge_intent(intent_id: str) -> bool:
    return intent_id in KNOWLEDGE_INTENTS
