#!/usr/bin/env python3
"""Precompute per-intent and per-capability centroids for the configured embedder."""

from __future__ import annotations

import json
import sys
from pathlib import Path

from intentifier.artifacts import hash_intents_file, save_artifacts_from_bank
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
        intents_hash = hash_intents_file(intents_path)
        npz_path, meta_path = save_artifacts_from_bank(
            artifacts_dir,
            bank=bank,
            embedder=embedder,
            intents_path=intents_path,
            intents_hash=intents_hash,
        )
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
    except (ConfigError, IntentDataError, OSError, ValueError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1

    print(f"Wrote {npz_path}")
    print(f"Wrote {meta_path}")
    print(
        f"capabilities={meta.get('capability_count')} intents={meta.get('intent_count')} "
        f"examples={meta.get('example_count')} dim={meta.get('embedding_dim')} "
        f"schema_version={meta.get('schema_version')}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
