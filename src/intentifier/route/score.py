"""Engineered confidence score + route choice (INIT-007 W3; INIT-008 W4)."""

from __future__ import annotations

import math
from collections.abc import Sequence

from intentifier.args.types import ArgsResult
from intentifier.classify import Prediction

# Soft cap: raw distance margin of 0.20 → norm_margin 1.0 (contracts / INIT).
MARGIN_SOFT_CAP = 0.20

ROUTE_DIRECT = "direct"
ROUTE_LLM = "llm"
ROUTE_ASK = "ask"
ROUTE_ABSTAIN = "abstain"

DEFAULT_STRONG_COMPLETE_BOOST = 0.15
DEFAULT_ABSTAIN_DISTANCE_MAX = 0.55


def margin_from_top_k(top_k: Sequence[tuple[str, float]]) -> float:
    """Top-1 vs top-2 cosine-distance gap; single candidate → +inf (max margin)."""
    if len(top_k) < 2:
        return math.inf
    return float(top_k[1][1]) - float(top_k[0][1])


def norm_margin(raw: float, *, soft_cap: float = MARGIN_SOFT_CAP) -> float:
    """Map raw distance gap into [0, 1]; +inf → 1.0."""
    if math.isinf(raw) and raw > 0:
        return 1.0
    if soft_cap <= 0:
        return 0.0
    return max(0.0, min(1.0, float(raw) / soft_cap))


def clamp01(value: float) -> float:
    return max(0.0, min(1.0, float(value)))


def extract_confidence(
    prediction: Prediction,
    args_result: ArgsResult,
    *,
    strong_complete_boost: float = DEFAULT_STRONG_COMPLETE_BOOST,
) -> float:
    """Weighted score + optional strong-complete boost (INIT-008 §8d)."""
    intent_m = margin_from_top_k(prediction.top_k)
    cap_m = margin_from_top_k(prediction.capability_top_k)
    complete = not args_result.missing_required
    boost = 0.0
    if complete and float(args_result.rule_strength) >= 0.9:
        boost = float(strong_complete_boost)
    return clamp01(
        0.40 * norm_margin(intent_m)
        + 0.20 * norm_margin(cap_m)
        + 0.40 * float(args_result.rule_strength)
        + boost
    )


def choose_route(
    prediction: Prediction,
    args_result: ArgsResult,
    *,
    confidence: float | None = None,
    tau: float = 0.75,
    intent_margin_min: float = 0.05,
    capability_margin_min: float = 0.05,
    abstain_distance_max: float = DEFAULT_ABSTAIN_DISTANCE_MAX,
    strong_complete_boost: float = DEFAULT_STRONG_COMPLETE_BOOST,
) -> str:
    """Incomplete → llm; weak-margin+high-d → abstain; else direct iff score≥τ and margins OK."""
    if args_result.missing_required:
        return ROUTE_LLM

    score = (
        confidence
        if confidence is not None
        else extract_confidence(
            prediction, args_result, strong_complete_boost=strong_complete_boost
        )
    )
    intent_m = margin_from_top_k(prediction.top_k)
    cap_m = margin_from_top_k(prediction.capability_top_k)

    intent_ok = math.isinf(intent_m) or intent_m >= intent_margin_min
    cap_ok = math.isinf(cap_m) or cap_m >= capability_margin_min
    margins_ok = intent_ok and cap_ok

    if not margins_ok and float(prediction.distance) > float(abstain_distance_max):
        return ROUTE_ABSTAIN

    if score >= tau and margins_ok:
        return ROUTE_DIRECT
    return ROUTE_LLM
