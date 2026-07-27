"""Confidence scoring and route decision (INIT-007 W3)."""

from intentifier.route.score import (
    MARGIN_SOFT_CAP,
    ROUTE_ASK,
    ROUTE_DIRECT,
    ROUTE_LLM,
    choose_route,
    extract_confidence,
    margin_from_top_k,
    norm_margin,
)
from intentifier.route.types import RouteDecision

__all__ = [
    "MARGIN_SOFT_CAP",
    "ROUTE_ASK",
    "ROUTE_DIRECT",
    "ROUTE_LLM",
    "RouteDecision",
    "choose_route",
    "extract_confidence",
    "margin_from_top_k",
    "norm_margin",
]
