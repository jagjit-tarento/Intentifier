"""Ask-merge dialogue: sticky intent, slot merge C, one follow-up (INIT-010 W5)."""

from __future__ import annotations

from typing import Any

from intentifier.args.extract import _RULES, _finalize_filled, _resolve_schema, extract_args
from intentifier.args.types import ArgsResult
from intentifier.classify import Prediction
from intentifier.config import Settings
from intentifier.llm import LlmPort
from intentifier.response import format_ask_merge_stop
from intentifier.route import ROUTE_ASK, RouteDecision
from intentifier.tools import ToolPort


def merge_nonempty(prior: dict[str, str], new: dict[str, str]) -> dict[str, str]:
    """Keep prior fills; overwrite only with non-empty new values."""
    out = dict(prior)
    for key, value in new.items():
        if value:
            out[key] = value
    return out


def args_result_from_filled(intent_id: str, filled: dict[str, str]) -> ArgsResult:
    """Apply schema constraints + enum validators to a merged fill dict."""
    intent_schema = _resolve_schema(intent_id, None)
    filled2, missing, strength, place_candidates = _finalize_filled(
        dict(filled),
        intent_schema,
        strong_rule=intent_id in _RULES,
    )
    return ArgsResult(
        intent_id=intent_id,
        cara_action=intent_schema.cara_action,
        args=filled2,
        missing_required=missing,
        unused_spans=(),
        rule_strength=strength,
        place_candidates=place_candidates,
    )


def sticky_merge_extract(
    original_utterance: str,
    follow_up: str,
    intent_id: str,
    prior_args: dict[str, str],
    *,
    settings: Settings | None = None,
    nlp: Any | None = None,
) -> ArgsResult:
    """Merge C: follow-up extract ⊕ prior; if still incomplete, concat extract ⊕ merge."""
    follow_result = extract_args(
        follow_up,
        intent_id,
        settings=settings,
        nlp=nlp,
    )
    merged = merge_nonempty(prior_args, follow_result.args)
    candidate = args_result_from_filled(intent_id, merged)
    if candidate.missing_required:
        concat = f"{original_utterance} {follow_up}".strip()
        concat_result = extract_args(
            concat,
            intent_id,
            settings=settings,
            nlp=nlp,
        )
        merged = merge_nonempty(merged, concat_result.args)
        candidate = args_result_from_filled(intent_id, merged)
    return candidate


def continue_ask_merge(
    prior: RouteDecision,
    original_utterance: str,
    follow_up: str,
    settings: Settings,
    *,
    nlp: Any | None = None,
    tool_port: ToolPort | None = None,
    llm_port: LlmPort | None = None,
) -> RouteDecision:
    """Sticky re-extract + score + route after one follow-up (never re-classifies).

    If still incomplete after merge + LlmPort repair, return clarify/stop (never direct).
    """
    from intentifier.pipeline import route_from_prediction

    prediction: Prediction = prior.prediction
    merged_args = sticky_merge_extract(
        original_utterance,
        follow_up,
        prediction.intent_id,
        dict(prior.args_result.args),
        settings=settings,
        nlp=nlp,
    )
    # LLM / phrase context sees both utterances.
    context_text = f"{original_utterance} {follow_up}".strip()
    decision = route_from_prediction(
        context_text,
        prediction,
        merged_args,
        settings,
        tool_port=tool_port,
        llm_port=llm_port,
    )
    if decision.route == ROUTE_ASK:
        missing = decision.args_result.missing_required
        return RouteDecision(
            prediction=prediction,
            args_result=decision.args_result,
            extract_confidence=decision.extract_confidence,
            route=ROUTE_ASK,
            tool_result=None,
            response_text=format_ask_merge_stop(missing),
            llm_used=decision.llm_used,
        )
    return decision
