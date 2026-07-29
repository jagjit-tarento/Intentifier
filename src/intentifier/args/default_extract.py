"""Type-platform fill when no dedicated intent rule (INIT-008 W3)."""

from __future__ import annotations

from intentifier.args.fillers import fill_by_schema
from intentifier.args.schema import IntentArgSchema


def default_fill(text: str, schema: IntentArgSchema) -> dict[str, str]:
    """Schema-driven type fillers for intents without a dedicated ``_RULES`` entry."""
    return fill_by_schema(text, schema)
