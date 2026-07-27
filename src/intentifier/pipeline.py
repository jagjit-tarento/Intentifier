"""Shared classify + extract + TSV log helpers (no Rich / Typer UI)."""

from __future__ import annotations

import json
from pathlib import Path

from intentifier.args import SLICE_INTENT_IDS, ArgsResult, extract_args
from intentifier.artifacts import ArtifactBundle
from intentifier.classify import Prediction, classify
from intentifier.config import Settings
from intentifier.logging_tsv import append_run


def resolve_path(path: Path) -> Path:
    """Resolve a path relative to cwd if the given path does not exist."""
    path = Path(path)
    if path.is_file() or path.is_dir():
        return path
    cwd_candidate = Path.cwd() / path
    if cwd_candidate.is_file() or cwd_candidate.is_dir():
        return cwd_candidate
    return path


def empty_args_result(intent_id: str) -> ArgsResult:
    """Placeholder when predicted intent is outside the arg-schema slice."""
    return ArgsResult(
        intent_id=intent_id,
        cara_action="",
        args={},
        missing_required=(),
    )


def format_args_for_tsv(args_result: ArgsResult) -> tuple[str, str]:
    """Serialize ArgsResult for runs.tsv (contracts §5d)."""
    args_json = json.dumps(args_result.args, separators=(",", ":"), sort_keys=True)
    missing = ";".join(args_result.missing_required)
    return args_json, missing


def args_result_for_prediction(text: str, intent_id: str) -> ArgsResult:
    """Extract args for slice intents; skip extract otherwise."""
    if intent_id not in SLICE_INTENT_IDS:
        return empty_args_result(intent_id)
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
    """Classify probe then extract args (or skip for non-slice intents)."""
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


def classify_and_log(
    text: str,
    input_mode: str,
    settings: Settings,
    *,
    artifacts_dir: Path | None = None,
    intents_path: Path | None = None,
    embedder=None,
    bundle: ArtifactBundle | None = None,
) -> tuple[Prediction, ArgsResult]:
    """Classify probe, extract args when in slice, append results/runs.tsv."""
    prediction, args_result = classify_and_extract(
        text,
        settings,
        artifacts_dir=artifacts_dir,
        intents_path=intents_path,
        embedder=embedder,
        bundle=bundle,
    )
    args_json, missing_required = format_args_for_tsv(args_result)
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
    )
    return prediction, args_result
