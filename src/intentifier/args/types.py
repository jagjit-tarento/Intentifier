"""Arg extract result types (INIT-INTENTIFIER-006)."""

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
