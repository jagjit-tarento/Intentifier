"""RouteDecision type (INIT-007 W3)."""

from __future__ import annotations

from dataclasses import dataclass

from intentifier.args.types import ArgsResult
from intentifier.classify import Prediction


@dataclass(frozen=True)
class RouteDecision:
    prediction: Prediction
    args_result: ArgsResult
    extract_confidence: float
    route: str  # direct | llm | ask (ask deferred to W5)
    tool_result: dict | None = None
    response_text: str = ""
    llm_used: bool = False
