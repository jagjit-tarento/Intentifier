"""Classify a probe via hard capability → intent hierarchy."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from time import perf_counter

import numpy as np

from intentifier.artifacts import ArtifactBundle, hash_intents_file, load_artifacts
from intentifier.compare.factory import build_comparison_engine
from intentifier.config import Settings
from intentifier.cues import match_intent_cue
from intentifier.embedders.factory import build_embedder


class ClassifyError(ValueError):
    """Artifact/env mismatch or classify failure."""


@dataclass(frozen=True)
class Prediction:
    capability_id: str
    capability_distance: float
    capability_top_k: list[tuple[str, float]]
    intent_id: str
    distance: float
    top_k: list[tuple[str, float]]
    embed_ms: float
    classify_ms: float
    total_ms: float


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
    bundle: ArtifactBundle | None = None,
) -> Prediction:
    """Embed probe; pick capability then intent within that capability.

    ``top_k`` clamps both capability and intent top-k lists.
    Intent ``top_k`` is ranked only among intents under the winning capability.

    Timing (INIT-004): ``embed_ms`` wraps probe ``embed_texts`` only;
    ``classify_ms`` wraps capability rank through intent rank (including mask/slice);
    ``total_ms`` is ``embed_ms + classify_ms``.

    Pass a preloaded ``bundle`` and/or ``embedder`` (e.g. from ``RuntimeSession``)
    to avoid reload/construction cost on each probe. When ``bundle`` is set,
    ``load_artifacts`` is skipped; ``assert_artifacts_match`` still runs.
    """
    if not text or not str(text).strip():
        raise ClassifyError("probe text must be non-empty")

    artifacts_dir = Path(artifacts_dir)
    if bundle is None:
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

    t0 = perf_counter()
    probe = active_embedder.embed_texts([text.strip()])
    embed_ms = (perf_counter() - t0) * 1000.0
    if probe.shape[0] != 1:
        raise ClassifyError(f"expected one probe vector, got shape {probe.shape}")

    probe_vec = probe[0]

    t1 = perf_counter()
    cap_ranking = engine.rank(probe_vec, bundle.capability_centroids, bundle.capability_ids)
    if not cap_ranking:
        raise ClassifyError("no capabilities available to classify against")

    k_cap = max(1, min(top_k, len(cap_ranking)))
    capability_top_k = cap_ranking[:k_cap]
    capability_id, capability_distance = capability_top_k[0]

    mask = np.asarray([cid == capability_id for cid in bundle.intent_capability_ids], dtype=bool)
    if not bool(mask.any()):
        raise ClassifyError(f"no intents under capability {capability_id!r} in artifacts")

    intent_ids_sub = [iid for iid, keep in zip(bundle.intent_ids, mask, strict=True) if keep]
    centroids_sub = np.asarray(bundle.centroids, dtype=np.float32)[mask]

    intent_ranking = engine.rank(probe_vec, centroids_sub, intent_ids_sub)
    if not intent_ranking:
        raise ClassifyError(f"no intents under capability {capability_id!r} in artifacts")
    classify_ms = (perf_counter() - t1) * 1000.0

    k_intent = max(1, min(top_k, len(intent_ranking)))
    top = intent_ranking[:k_intent]
    intent_id, distance = top[0]
    total_ms = embed_ms + classify_ms

    cue = match_intent_cue(text.strip())
    if cue is not None:
        cue_cap, cue_intent = cue
        # Force schema for high-precision phrases (avoids places↔distance cascades).
        # Treat cue hits as confident so route can go direct when extract completes.
        capability_id = cue_cap
        capability_distance = 0.0
        capability_top_k = [(cue_cap, 0.0)] + [
            pair for pair in capability_top_k if pair[0] != cue_cap
        ]
        capability_top_k = capability_top_k[:k_cap]
        intent_id = cue_intent
        distance = 0.0
        top = [(cue_intent, 0.0)] + [pair for pair in top if pair[0] != cue_intent]
        top = top[:k_intent]

    return Prediction(
        capability_id=capability_id,
        capability_distance=capability_distance,
        capability_top_k=capability_top_k,
        intent_id=intent_id,
        distance=distance,
        top_k=top,
        embed_ms=embed_ms,
        classify_ms=classify_ms,
        total_ms=total_ms,
    )
