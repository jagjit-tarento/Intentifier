"""Verify HF precompute on mini fixture (skippable)."""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

from intentifier.artifacts import hash_intents_file, load_artifacts, save_artifacts_from_bank
from intentifier.config import ConfigError, Settings
from intentifier.data.intents import IntentBank, IntentDataError
from intentifier.embedders.hf import HfEmbedder

REPO_ROOT = Path(__file__).resolve().parents[2]
FIXTURE = REPO_ROOT / "tests" / "fixtures" / "intents_mini.yaml"


def main() -> int:
    env_path = REPO_ROOT / ".env"
    if not env_path.is_file():
        print(
            f"FAIL: required .env missing at {env_path}. Run: cp .env.example .env",
            file=sys.stderr,
        )
        return 1

    try:
        settings = Settings.load(env_path)
    except ConfigError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1

    verify_hf_env = os.environ.get("VERIFY_HF")
    if verify_hf_env is not None:
        enabled = verify_hf_env.strip() not in {"0", "false", "False", "no", "NO"}
    else:
        enabled = settings.verify_hf

    if not enabled:
        print("SKIP verify_precompute_hf_fixture (VERIFY_HF=0)")
        return 0

    if not FIXTURE.is_file():
        print(f"FAIL: missing fixture {FIXTURE}", file=sys.stderr)
        return 1

    try:
        bank = IntentBank.load(FIXTURE)
        embedder = HfEmbedder(settings.embedding_model)
        intents_hash = hash_intents_file(FIXTURE)
        with tempfile.TemporaryDirectory(prefix="intentifier-hf-") as tmp:
            out = Path(tmp)
            save_artifacts_from_bank(
                out,
                bank=bank,
                embedder=embedder,
                intents_path=FIXTURE,
                intents_hash=intents_hash,
            )
            bundle = load_artifacts(out)
    except (ConfigError, IntentDataError, OSError, ValueError, ImportError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1

    if bundle.meta.get("schema_version") != 2:
        print("FAIL: schema_version != 2", file=sys.stderr)
        return 1
    if bundle.centroids.ndim != 2:
        print("FAIL: centroids not 2-D", file=sys.stderr)
        return 1
    if bundle.centroids.shape[0] != len(bank):
        print("FAIL: intent count mismatch", file=sys.stderr)
        return 1
    if bundle.capability_centroids.shape[0] != len(bank.capabilities):
        print("FAIL: capability count mismatch", file=sys.stderr)
        return 1
    if len(bundle.intent_capability_ids) != len(bundle.intent_ids):
        print("FAIL: intent_capability_ids length mismatch", file=sys.stderr)
        return 1
    if bundle.meta.get("intents_hash") != intents_hash:
        print("FAIL: intents_hash mismatch", file=sys.stderr)
        return 1
    if bundle.meta.get("capability_count") != len(bank.capabilities):
        print("FAIL: meta capability_count mismatch", file=sys.stderr)
        return 1

    print(
        f"PASS verify_precompute_hf_fixture capabilities={len(bank.capabilities)} "
        f"intents={len(bank)} dim={bundle.centroids.shape[1]} "
        f"model={settings.embedding_model} schema_version=2"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
