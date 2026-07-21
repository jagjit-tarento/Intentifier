"""Save/load intent centroid artifacts."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

from intentifier.embedders.base import Embedder


def hash_intents_file(path: Path) -> str:
    digest = hashlib.sha256()
    digest.update(path.read_bytes())
    return digest.hexdigest()


@dataclass(frozen=True)
class ArtifactBundle:
    intent_ids: list[str]
    centroids: np.ndarray
    example_counts: np.ndarray
    meta: dict


def save_artifacts(
    artifacts_dir: Path,
    *,
    intent_ids: list[str],
    centroids: np.ndarray,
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

    np.savez(
        npz_path,
        intent_ids=np.asarray(intent_ids, dtype=object),
        centroids=np.asarray(centroids, dtype=np.float32),
        example_counts=np.asarray(example_counts, dtype=np.int32),
    )

    meta = {
        "schema_version": 1,
        "embedder": embedder.name,
        "embedding_model": embedder.model_id,
        "embedding_dim": int(centroids.shape[1]),
        "comparison_method_default": "cosine_distance",
        "intents_path": str(intents_path),
        "intents_hash": intents_hash,
        "created_at": datetime.now(UTC).isoformat(),
        "intent_count": len(intent_ids),
        "example_count": int(example_count),
    }
    meta_path.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    return npz_path, meta_path


def load_artifacts(artifacts_dir: Path) -> ArtifactBundle:
    artifacts_dir = Path(artifacts_dir)
    npz_path = artifacts_dir / "intent_centroids.npz"
    meta_path = artifacts_dir / "meta.json"
    if not npz_path.is_file() or not meta_path.is_file():
        raise FileNotFoundError(f"Missing artifacts in {artifacts_dir}")

    with np.load(npz_path, allow_pickle=True) as data:
        intent_ids = [str(x) for x in data["intent_ids"].tolist()]
        centroids = np.asarray(data["centroids"], dtype=np.float32)
        example_counts = np.asarray(data["example_counts"], dtype=np.int32)

    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    return ArtifactBundle(
        intent_ids=intent_ids,
        centroids=centroids,
        example_counts=example_counts,
        meta=meta,
    )
