"""Confidence scoring and route decision (INIT-007 W3; INIT-008 W4)."""

from intentifier.route.score import (
    DEFAULT_ABSTAIN_DISTANCE_MAX,
    DEFAULT_STRONG_COMPLETE_BOOST,
    MARGIN_SOFT_CAP,
    ROUTE_ABSTAIN,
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
    "DEFAULT_ABSTAIN_DISTANCE_MAX",
    "DEFAULT_STRONG_COMPLETE_BOOST",
    "MARGIN_SOFT_CAP",
    "ROUTE_ABSTAIN",
    "ROUTE_ASK",
    "ROUTE_DIRECT",
    "ROUTE_LLM",
    "RouteDecision",
    "choose_route",
    "extract_confidence",
    "margin_from_top_k",
    "norm_margin",
]
