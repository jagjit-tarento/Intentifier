"""Classify a probe string against precomputed intent centroids."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from intentifier.artifacts import hash_intents_file, load_artifacts
from intentifier.compare.factory import build_comparison_engine
from intentifier.config import Settings
from intentifier.embedders.factory import build_embedder


class ClassifyError(ValueError):
    """Artifact/env mismatch or classify failure."""


@dataclass(frozen=True)
class Prediction:
    intent_id: str
    distance: float
    top_k: list[tuple[str, float]]


def assert_artifacts_match(
    settings: Settings,
    meta: dict,
    intents_path: Path,
) -> None:
    if settings.comparison_method != "cosine_distance":
        raise ClassifyError(
            f"COMPARISON_METHOD={settings.comparison_method!r} is not supported; "
            "expected cosine_distance"
        )

    meta_method = meta.get("comparison_method_default")
    if meta_method is not None and meta_method != settings.comparison_method:
        raise ClassifyError(
            f"comparison_method mismatch: settings={settings.comparison_method!r} "
            f"meta={meta_method!r}"
        )

    if meta.get("embedder") != settings.embedder:
        raise ClassifyError(
            f"embedder mismatch: settings={settings.embedder!r} meta={meta.get('embedder')!r}"
        )

    if meta.get("embedding_model") != settings.embedding_model:
        raise ClassifyError(
            f"embedding_model mismatch: settings={settings.embedding_model!r} "
            f"meta={meta.get('embedding_model')!r}"
        )

    current_hash = hash_intents_file(Path(intents_path))
    meta_hash = meta.get("intents_hash")
    if meta_hash != current_hash:
        raise ClassifyError(
            f"intents_hash mismatch: re-run precompute "
            f"(meta={meta_hash!r} current={current_hash!r})"
        )

    schema = meta.get("schema_version")
    if schema != 2:
        raise ClassifyError(
            f"artifacts schema_version={schema!r}; expected 2 "
            "(re-run scripts/precompute_intent_embeddings.py)"
        )


def classify(
    text: str,
    *,
    settings: Settings,
    artifacts_dir: Path,
    intents_path: Path | None = None,
    top_k: int = 3,
    embedder=None,
) -> Prediction:
    """Embed probe and pick nearest intent centroid by cosine distance."""
    if not text or not str(text).strip():
        raise ClassifyError("probe text must be non-empty")

    artifacts_dir = Path(artifacts_dir)
    try:
        bundle = load_artifacts(artifacts_dir)
    except ValueError as exc:
        raise ClassifyError(str(exc)) from exc

    resolved_intents = (
        Path(intents_path)
        if intents_path is not None
        else Path(bundle.meta.get("intents_path", settings.intents_path))
    )
    if not resolved_intents.is_absolute():
        # Prefer path relative to cwd when meta stored relative paths.
        candidate = Path.cwd() / resolved_intents
        if candidate.is_file():
            resolved_intents = candidate
        elif settings.intents_path.is_file():
            resolved_intents = settings.intents_path
        elif (Path.cwd() / settings.intents_path).is_file():
            resolved_intents = Path.cwd() / settings.intents_path

    assert_artifacts_match(settings, bundle.meta, resolved_intents)

    engine = build_comparison_engine(settings)
    active_embedder = embedder if embedder is not None else build_embedder(settings)
    probe = active_embedder.embed_texts([text.strip()])
    if probe.shape[0] != 1:
        raise ClassifyError(f"expected one probe vector, got shape {probe.shape}")

    ranking = engine.rank(probe[0], bundle.centroids, bundle.intent_ids)
    if not ranking:
        raise ClassifyError("no intents available to classify against")

    k = max(1, min(top_k, len(ranking)))
    top = ranking[:k]
    best_id, best_dist = top[0]
    return Prediction(intent_id=best_id, distance=best_dist, top_k=top)
