"""Shared classify + extract + route + tool/llm + TSV log helpers."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from intentifier.args import ArgsResult, extract_args
from intentifier.artifacts import ArtifactBundle
from intentifier.classify import Prediction, classify
from intentifier.config import Settings
from intentifier.llm import LlmPort, build_llm_port, is_knowledge_intent
from intentifier.llm.repair import prediction_after_repair
from intentifier.logging_tsv import append_run
from intentifier.response import (
    format_abstain_message,
    format_ask_message,
    format_direct_response,
)
from intentifier.route import (
    ROUTE_ABSTAIN,
    ROUTE_ASK,
    ROUTE_DIRECT,
    ROUTE_LLM,
    RouteDecision,
    choose_route,
    extract_confidence,
)
from intentifier.tools import ToolPort, build_tool_port


def resolve_path(path: Path) -> Path:
    """Resolve a path relative to cwd if the given path does not exist."""
    path = Path(path)
    if path.is_file() or path.is_dir():
        return path
    cwd_candidate = Path.cwd() / path
    if cwd_candidate.is_file() or cwd_candidate.is_dir():
        return cwd_candidate
    return path


def format_args_for_tsv(args_result: ArgsResult) -> tuple[str, str]:
    """Serialize ArgsResult for runs.tsv (contracts §5d)."""
    args_json = json.dumps(args_result.args, separators=(",", ":"), sort_keys=True)
    missing = ";".join(args_result.missing_required)
    return args_json, missing


def args_result_for_prediction(
    text: str,
    intent_id: str,
    *,
    settings: Settings | None = None,
    nlp: Any | None = None,
) -> ArgsResult:
    """Extract args for the predicted intent (full-bank schemas; INIT-007 W2)."""
    extract_engine = settings.extract_engine if settings is not None else None
    return extract_args(
        text,
        intent_id,
        extract_engine=extract_engine,
        nlp=nlp,
        settings=settings,
    )


def classify_and_extract(
    text: str,
    settings: Settings,
    *,
    artifacts_dir: Path | None = None,
    intents_path: Path | None = None,
    embedder=None,
    bundle: ArtifactBundle | None = None,
    nlp: Any | None = None,
) -> tuple[Prediction, ArgsResult]:
    """Classify probe then extract args for the predicted intent."""
    if artifacts_dir is not None:
        art_dir = Path(artifacts_dir)
    else:
        art_dir = resolve_path(settings.artifacts_dir)
    if intents_path is not None:
        intents = Path(intents_path)
    else:
        intents = resolve_path(settings.intents_path)

    prediction = classify(
        text,
        settings=settings,
        artifacts_dir=art_dir,
        intents_path=intents,
        embedder=embedder,
        bundle=bundle,
    )
    args_result = args_result_for_prediction(
        text,
        prediction.intent_id,
        settings=settings,
        nlp=nlp,
    )
    return prediction, args_result


def route_from_prediction(
    text: str,
    prediction: Prediction,
    args_result: ArgsResult,
    settings: Settings,
    *,
    tool_port: ToolPort | None = None,
    llm_port: LlmPort | None = None,
) -> RouteDecision:
    """Score, route, and invoke ToolPort / LlmPort for a fixed Prediction + ArgsResult."""
    confidence = extract_confidence(
        prediction,
        args_result,
        strong_complete_boost=settings.route_strong_complete_boost,
    )
    initial_route = choose_route(
        prediction,
        args_result,
        confidence=confidence,
        tau=settings.route_confidence_tau,
        intent_margin_min=settings.route_intent_margin_min,
        capability_margin_min=settings.route_capability_margin_min,
        abstain_distance_max=settings.route_abstain_distance_max,
        strong_complete_boost=settings.route_strong_complete_boost,
    )
    tools = tool_port if tool_port is not None else build_tool_port(settings)
    llms = llm_port if llm_port is not None else build_llm_port(settings)

    if initial_route == ROUTE_DIRECT and not is_knowledge_intent(prediction.intent_id):
        tool_result = tools.invoke(args_result.cara_action, dict(args_result.args))
        return RouteDecision(
            prediction=prediction,
            args_result=args_result,
            extract_confidence=confidence,
            route=ROUTE_DIRECT,
            tool_result=tool_result,
            response_text=format_direct_response(args_result.cara_action, args_result.args),
            llm_used=False,
        )

    if initial_route == ROUTE_ABSTAIN:
        return RouteDecision(
            prediction=prediction,
            args_result=args_result,
            extract_confidence=confidence,
            route=ROUTE_ABSTAIN,
            tool_result=None,
            response_text=format_abstain_message(),
            llm_used=False,
        )

    # PlaceResolve N-match → ask (no silent LLM city pick; INIT-012 W5).
    if args_result.place_candidates:
        return RouteDecision(
            prediction=prediction,
            args_result=args_result,
            extract_confidence=confidence,
            route=ROUTE_ASK,
            tool_result=None,
            response_text=format_ask_message(
                args_result.missing_required,
                args_result.place_candidates,
            ),
            llm_used=False,
        )

    # llm path, or knowledge diverted from direct (never ToolPort for knowledge)
    if initial_route == ROUTE_DIRECT and is_knowledge_intent(prediction.intent_id):
        return RouteDecision(
            prediction=prediction,
            args_result=args_result,
            extract_confidence=confidence,
            route=ROUTE_LLM,
            tool_result=None,
            response_text=llms.phrase_knowledge(text, prediction, args_result),
            llm_used=True,
        )

    repair = llms.repair_or_decide(text, prediction, args_result)
    if not repair.ready:
        return RouteDecision(
            prediction=prediction,
            args_result=repair.args_result,
            extract_confidence=confidence,
            route=ROUTE_ASK,
            tool_result=None,
            response_text=repair.ask_message or "",
            llm_used=True,
        )

    args_result = repair.args_result
    prediction = prediction_after_repair(prediction, args_result.intent_id)
    if args_result.place_candidates:
        return RouteDecision(
            prediction=prediction,
            args_result=args_result,
            extract_confidence=confidence,
            route=ROUTE_ASK,
            tool_result=None,
            response_text=format_ask_message(
                args_result.missing_required,
                args_result.place_candidates,
            ),
            llm_used=True,
        )

    if is_knowledge_intent(prediction.intent_id):
        return RouteDecision(
            prediction=prediction,
            args_result=args_result,
            extract_confidence=confidence,
            route=ROUTE_LLM,
            tool_result=None,
            response_text=llms.phrase_knowledge(text, prediction, args_result),
            llm_used=True,
        )

    tool_result = tools.invoke(args_result.cara_action, dict(args_result.args))
    return RouteDecision(
        prediction=prediction,
        args_result=args_result,
        extract_confidence=confidence,
        route=ROUTE_LLM,
        tool_result=tool_result,
        response_text=llms.phrase(args_result.cara_action, dict(args_result.args), tool_result),
        llm_used=True,
    )


def classify_and_route(
    text: str,
    settings: Settings,
    *,
    artifacts_dir: Path | None = None,
    intents_path: Path | None = None,
    embedder=None,
    bundle: ArtifactBundle | None = None,
    nlp: Any | None = None,
    tool_port: ToolPort | None = None,
    llm_port: LlmPort | None = None,
) -> RouteDecision:
    """Classify, extract, score, route, and invoke ToolPort / LlmPort (INIT-007 W5)."""
    prediction, args_result = classify_and_extract(
        text,
        settings,
        artifacts_dir=artifacts_dir,
        intents_path=intents_path,
        embedder=embedder,
        bundle=bundle,
        nlp=nlp,
    )
    return route_from_prediction(
        text,
        prediction,
        args_result,
        settings,
        tool_port=tool_port,
        llm_port=llm_port,
    )


def _append_decision_run(
    text: str,
    input_mode: str,
    settings: Settings,
    decision: RouteDecision,
) -> None:
    prediction = decision.prediction
    args_result = decision.args_result
    args_json, missing_required = format_args_for_tsv(args_result)
    tool_action = args_result.cara_action if decision.tool_result is not None else ""
    append_run(
        settings.results_dir,
        embedder=settings.embedder,
        embedding_model=settings.embedding_model,
        comparison_method=settings.comparison_method,
        input_mode=input_mode,
        input_text=text,
        predicted_capability=prediction.capability_id,
        capability_distance=prediction.capability_distance,
        top3_capabilities=list(prediction.capability_top_k),
        predicted_intent=prediction.intent_id,
        distance=prediction.distance,
        top3_intents=list(prediction.top_k),
        gold_intent="",
        correct="",
        embed_ms=prediction.embed_ms,
        classify_ms=prediction.classify_ms,
        total_ms=prediction.total_ms,
        args_json=args_json,
        missing_required=missing_required,
        extract_confidence=f"{decision.extract_confidence}",
        route=decision.route,
        tool_action=tool_action,
        llm_used="true" if decision.llm_used else "false",
        response_text=decision.response_text,
    )


def classify_and_log(
    text: str,
    input_mode: str,
    settings: Settings,
    *,
    artifacts_dir: Path | None = None,
    intents_path: Path | None = None,
    embedder=None,
    bundle: ArtifactBundle | None = None,
    nlp: Any | None = None,
    tool_port: ToolPort | None = None,
    llm_port: LlmPort | None = None,
) -> RouteDecision:
    """Classify/route/invoke and append results/runs.tsv; return RouteDecision."""
    decision = classify_and_route(
        text,
        settings,
        artifacts_dir=artifacts_dir,
        intents_path=intents_path,
        embedder=embedder,
        bundle=bundle,
        nlp=nlp,
        tool_port=tool_port,
        llm_port=llm_port,
    )
    _append_decision_run(text, input_mode, settings, decision)
    return decision


def continue_ask_merge_and_log(
    prior: RouteDecision,
    original_utterance: str,
    follow_up: str,
    input_mode: str,
    settings: Settings,
    *,
    nlp: Any | None = None,
    tool_port: ToolPort | None = None,
    llm_port: LlmPort | None = None,
) -> RouteDecision:
    """Sticky ask-merge follow-up + append runs.tsv (INIT-010 W5)."""
    from intentifier.ask_merge import continue_ask_merge

    decision = continue_ask_merge(
        prior,
        original_utterance,
        follow_up,
        settings,
        nlp=nlp,
        tool_port=tool_port,
        llm_port=llm_port,
    )
    _append_decision_run(follow_up, input_mode, settings, decision)
    return decision
