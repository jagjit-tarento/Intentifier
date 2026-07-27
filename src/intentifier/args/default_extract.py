"""Default weak slot fill when no dedicated rule module (INIT-007 W2)."""

from __future__ import annotations

from intentifier.args.schema import IntentArgSchema


def default_fill(_text: str, _schema: IntentArgSchema) -> dict[str, str]:
    """Conservative default: leave slots empty; completeness marks missing_required.

    Prefer empty+missing over brittle heuristics (Implementation-Plan W2).
    """
    return {}
