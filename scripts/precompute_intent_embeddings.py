#!/usr/bin/env python3
"""Precompute per-intent example centroids for the configured embedder."""

from __future__ import annotations

import sys
from pathlib import Path

from intentifier.artifacts import hash_intents_file, save_artifacts
from intentifier.centroid import compute_centroids
from intentifier.config import ConfigError, Settings
from intentifier.data.intents import IntentBank, IntentDataError
from intentifier.embedders import build_embedder


def main() -> int:
    repo_root = Path.cwd()
    env_path = repo_root / ".env"
    try:
        settings = Settings.load(env_path)
    except ConfigError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1

    intents_path = (
        settings.intents_path
        if settings.intents_path.is_absolute()
        else repo_root / settings.intents_path
    )
    artifacts_dir = (
        settings.artifacts_dir
        if settings.artifacts_dir.is_absolute()
        else repo_root / settings.artifacts_dir
    )

    try:
        bank = IntentBank.load(intents_path)
        embedder = build_embedder(settings)
        intent_ids, centroids, counts = compute_centroids(bank, embedder)
        intents_hash = hash_intents_file(intents_path)
        example_count = int(counts.sum())
        npz_path, meta_path = save_artifacts(
            artifacts_dir,
            intent_ids=intent_ids,
            centroids=centroids,
            example_counts=counts,
            embedder=embedder,
            intents_path=intents_path,
            intents_hash=intents_hash,
            example_count=example_count,
        )
    except (ConfigError, IntentDataError, OSError, ValueError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1

    print(f"Wrote {npz_path}")
    print(f"Wrote {meta_path}")
    print(f"intents={len(intent_ids)} examples={example_count} dim={centroids.shape[1]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
