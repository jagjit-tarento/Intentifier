"""Engineered confidence score + route choice (INIT-007 W3)."""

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
) -> float:
    """Weighted score: 0.40 intent + 0.20 capability + 0.40 rule_strength."""
    intent_m = margin_from_top_k(prediction.top_k)
    cap_m = margin_from_top_k(prediction.capability_top_k)
    return clamp01(
        0.40 * norm_margin(intent_m)
        + 0.20 * norm_margin(cap_m)
        + 0.40 * float(args_result.rule_strength)
    )


def choose_route(
    prediction: Prediction,
    args_result: ArgsResult,
    *,
    confidence: float | None = None,
    tau: float = 0.75,
    intent_margin_min: float = 0.05,
    capability_margin_min: float = 0.05,
) -> str:
    """Incomplete → llm; else direct iff score≥τ and margins ≥ floors."""
    if args_result.missing_required:
        return ROUTE_LLM

    score = confidence if confidence is not None else extract_confidence(prediction, args_result)
    intent_m = margin_from_top_k(prediction.top_k)
    cap_m = margin_from_top_k(prediction.capability_top_k)

    intent_ok = math.isinf(intent_m) or intent_m >= intent_margin_min
    cap_ok = math.isinf(cap_m) or cap_m >= capability_margin_min

    if score >= tau and intent_ok and cap_ok:
        return ROUTE_DIRECT
    return ROUTE_LLM
