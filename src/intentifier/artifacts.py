"""Save/load intent + capability centroid artifacts (schema_version 2)."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

from intentifier.centroid import compute_capability_centroids, compute_centroids
from intentifier.data.intents import IntentBank
from intentifier.embedders.base import Embedder


def hash_intents_file(path: Path) -> str:
    digest = hashlib.sha256()
    digest.update(path.read_bytes())
    return digest.hexdigest()


@dataclass(frozen=True)
class ArtifactBundle:
    capability_ids: list[str]
    capability_centroids: np.ndarray
    capability_example_counts: np.ndarray
    intent_ids: list[str]
    centroids: np.ndarray
    intent_capability_ids: list[str]
    example_counts: np.ndarray
    meta: dict


def save_artifacts(
    artifacts_dir: Path,
    *,
    capability_ids: list[str],
    capability_centroids: np.ndarray,
    capability_example_counts: np.ndarray,
    intent_ids: list[str],
    centroids: np.ndarray,
    intent_capability_ids: list[str],
    example_counts: np.ndarray,
    embedder: Embedder,
    intents_path: Path,
    intents_hash: str,
    example_count: int,
) -> tuple[Path, Path]:
    artifacts_dir = Path(artifacts_dir)
    artifacts_dir.mkdir(parents=True, exist_ok=True)

    npz_path = artifacts_dir / "intent_centroids.npz"
    meta_path = artifacts_dir / "meta.json"

    intent_centroids = np.asarray(centroids, dtype=np.float32)
    np.savez(
        npz_path,
        capability_ids=np.asarray(capability_ids, dtype=object),
        capability_centroids=np.asarray(capability_centroids, dtype=np.float32),
        capability_example_counts=np.asarray(capability_example_counts, dtype=np.int32),
        intent_ids=np.asarray(intent_ids, dtype=object),
        centroids=intent_centroids,
        intent_centroids=intent_centroids,
        example_counts=np.asarray(example_counts, dtype=np.int32),
        intent_capability_ids=np.asarray(intent_capability_ids, dtype=object),
    )

    meta = {
        "schema_version": 2,
        "embedder": embedder.name,
        "embedding_model": embedder.model_id,
        "embedding_dim": int(intent_centroids.shape[1]),
        "comparison_method_default": "cosine_distance",
        "intents_path": str(intents_path),
        "intents_hash": intents_hash,
        "created_at": datetime.now(UTC).isoformat(),
        "capability_count": len(capability_ids),
        "intent_count": len(intent_ids),
        "example_count": int(example_count),
    }
    meta_path.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    return npz_path, meta_path


def save_artifacts_from_bank(
    artifacts_dir: Path,
    *,
    bank: IntentBank,
    embedder: Embedder,
    intents_path: Path,
    intents_hash: str | None = None,
) -> tuple[Path, Path]:
    """Embed bank intents, aggregate capability centroids, write schema 2 artifacts."""
    intent_ids, centroids, counts, intent_capability_ids = compute_centroids(bank, embedder)
    capability_ids = list(bank.capability_ids)
    cap_centroids, cap_counts = compute_capability_centroids(
        intent_centroids=centroids,
        example_counts=counts,
        intent_capability_ids=intent_capability_ids,
        capability_ids=capability_ids,
    )
    digest = intents_hash if intents_hash is not None else hash_intents_file(intents_path)
    return save_artifacts(
        artifacts_dir,
        capability_ids=capability_ids,
        capability_centroids=cap_centroids,
        capability_example_counts=cap_counts,
        intent_ids=intent_ids,
        centroids=centroids,
        intent_capability_ids=intent_capability_ids,
        example_counts=counts,
        embedder=embedder,
        intents_path=intents_path,
        intents_hash=digest,
        example_count=int(counts.sum()),
    )


def load_artifacts(artifacts_dir: Path) -> ArtifactBundle:
    artifacts_dir = Path(artifacts_dir)
    npz_path = artifacts_dir / "intent_centroids.npz"
    meta_path = artifacts_dir / "meta.json"
    if not npz_path.is_file() or not meta_path.is_file():
        raise FileNotFoundError(f"Missing artifacts in {artifacts_dir}")

    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    schema = meta.get("schema_version")
    if schema != 2:
        raise ValueError(
            f"Unsupported artifacts schema_version={schema!r}; expected 2 "
            "(re-run scripts/precompute_intent_embeddings.py)"
        )

    with np.load(npz_path, allow_pickle=True) as data:
        required = {
            "capability_ids",
            "capability_centroids",
            "capability_example_counts",
            "intent_ids",
            "centroids",
            "example_counts",
            "intent_capability_ids",
        }
        missing = sorted(required - set(data.files))
        if missing:
            raise ValueError(f"Artifacts npz missing keys: {missing}")

        capability_ids = [str(x) for x in data["capability_ids"].tolist()]
        capability_centroids = np.asarray(data["capability_centroids"], dtype=np.float32)
        capability_example_counts = np.asarray(data["capability_example_counts"], dtype=np.int32)
        intent_ids = [str(x) for x in data["intent_ids"].tolist()]
        centroids = np.asarray(data["centroids"], dtype=np.float32)
        example_counts = np.asarray(data["example_counts"], dtype=np.int32)
        intent_capability_ids = [str(x) for x in data["intent_capability_ids"].tolist()]

    return ArtifactBundle(
        capability_ids=capability_ids,
        capability_centroids=capability_centroids,
        capability_example_counts=capability_example_counts,
        intent_ids=intent_ids,
        centroids=centroids,
        intent_capability_ids=intent_capability_ids,
        example_counts=example_counts,
        meta=meta,
    )
