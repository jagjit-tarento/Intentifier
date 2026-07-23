"""Shared classify + TSV log helpers (no Rich / Typer UI)."""

from __future__ import annotations

from pathlib import Path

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


def classify_and_log(
    text: str,
    input_mode: str,
    settings: Settings,
    *,
    artifacts_dir: Path | None = None,
    intents_path: Path | None = None,
    embedder=None,
    bundle: ArtifactBundle | None = None,
) -> Prediction:
    """Classify probe and append results/runs.tsv. No console output."""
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
    )
    return prediction
