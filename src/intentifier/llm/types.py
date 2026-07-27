"""LlmPort repair decision type (INIT-007 W5)."""

from __future__ import annotations

from dataclasses import dataclass

from intentifier.args.types import ArgsResult


@dataclass(frozen=True)
class RepairDecision:
    args_result: ArgsResult
    ready: bool
    ask_message: str | None = None
