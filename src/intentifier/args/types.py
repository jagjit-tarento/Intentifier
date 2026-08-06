"""Arg extract result types (INIT-007 W2 — rule_strength)."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ArgsResult:
    """Sibling to Prediction — filled slots + missing-required (contracts §7b)."""

    intent_id: str
    cara_action: str
    args: dict[str, str]
    missing_required: tuple[str, ...]
    unused_spans: tuple[str, ...] = ()
    rule_strength: float = 1.0
    place_candidates: tuple[str, ...] = ()
