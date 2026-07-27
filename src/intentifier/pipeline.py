"""Shared classify + extract + route + tool + TSV log helpers (no Rich / Typer UI)."""

from __future__ import annotations

import json
from pathlib import Path

from intentifier.args import ArgsResult, extract_args
from intentifier.artifacts import ArtifactBundle
from intentifier.classify import Prediction, classify
from intentifier.config import Settings
from intentifier.logging_tsv import append_run
from intentifier.route import RouteDecision, choose_route, extract_confidence
from intentifier.tools import ToolPort, build_tool_port, invoke_for_route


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


def args_result_for_prediction(text: str, intent_id: str) -> ArgsResult:
    """Extract args for the predicted intent (full-bank schemas; INIT-007 W2)."""
    return extract_args(text, intent_id)


def classify_and_extract(
    text: str,
    settings: Settings,
    *,
    artifacts_dir: Path | None = None,
    intents_path: Path | None = None,
    embedder=None,
    bundle: ArtifactBundle | None = None,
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
    args_result = args_result_for_prediction(text, prediction.intent_id)
    return prediction, args_result


def classify_and_route(
    text: str,
    settings: Settings,
    *,
    artifacts_dir: Path | None = None,
    intents_path: Path | None = None,
    embedder=None,
    bundle: ArtifactBundle | None = None,
    tool_port: ToolPort | None = None,
) -> RouteDecision:
    """Classify, extract, score, route, and invoke ToolPort when direct (INIT-007 W4)."""
    prediction, args_result = classify_and_extract(
        text,
        settings,
        artifacts_dir=artifacts_dir,
        intents_path=intents_path,
        embedder=embedder,
        bundle=bundle,
    )
    confidence = extract_confidence(prediction, args_result)
    route = choose_route(
        prediction,
        args_result,
        confidence=confidence,
        tau=settings.route_confidence_tau,
        intent_margin_min=settings.route_intent_margin_min,
        capability_margin_min=settings.route_capability_margin_min,
    )
    port = tool_port if tool_port is not None else build_tool_port(settings)
    tool_result, _tool_action = invoke_for_route(route, args_result, port)
    return RouteDecision(
        prediction=prediction,
        args_result=args_result,
        extract_confidence=confidence,
        route=route,
        tool_result=tool_result,
        response_text="",
        llm_used=False,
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
    tool_port: ToolPort | None = None,
) -> tuple[Prediction, ArgsResult]:
    """Classify probe, extract args, score route, invoke tool if direct, append TSV."""
    decision = classify_and_route(
        text,
        settings,
        artifacts_dir=artifacts_dir,
        intents_path=intents_path,
        embedder=embedder,
        bundle=bundle,
        tool_port=tool_port,
    )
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
    )
    return prediction, args_result
