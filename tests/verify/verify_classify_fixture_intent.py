"""Verify classify on mini fixture with live HF (skippable)."""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

from intentifier.artifacts import hash_intents_file, save_artifacts_from_bank
from intentifier.classify import ClassifyError, classify
from intentifier.config import ConfigError, Settings
from intentifier.data.intents import IntentBank, IntentDataError
from intentifier.embedders.hf import HfEmbedder

REPO_ROOT = Path(__file__).resolve().parents[2]
FIXTURE = REPO_ROOT / "tests" / "fixtures" / "intents_mini.yaml"
PROBE = "How far is Mysore from here?"
EXPECTED = "distance"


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
        print("SKIP verify_classify_fixture_intent (VERIFY_HF=0)")
        return 0

    if not FIXTURE.is_file():
        print(f"FAIL: missing fixture {FIXTURE}", file=sys.stderr)
        return 1

    try:
        bank = IntentBank.load(FIXTURE)
        embedder = HfEmbedder(settings.embedding_model)
        intents_hash = hash_intents_file(FIXTURE)
        with tempfile.TemporaryDirectory(prefix="intentifier-classify-") as tmp:
            out = Path(tmp)
            save_artifacts_from_bank(
                out,
                bank=bank,
                embedder=embedder,
                intents_path=FIXTURE,
                intents_hash=intents_hash,
            )
            pred = classify(
                PROBE,
                settings=settings,
                artifacts_dir=out,
                intents_path=FIXTURE,
                embedder=embedder,
            )
    except (ConfigError, IntentDataError, ClassifyError, OSError, ValueError, ImportError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1

    expected_capability = "navigation"
    if pred.capability_id != expected_capability:
        print(
            f"FAIL: expected capability={expected_capability!r} got={pred.capability_id!r}",
            file=sys.stderr,
        )
        return 1

    if pred.intent_id != EXPECTED:
        print(
            f"FAIL: expected intent={EXPECTED!r} got={pred.intent_id!r} top_k={pred.top_k}",
            file=sys.stderr,
        )
        return 1

    print(
        f"PASS verify_classify_fixture_intent capability={pred.capability_id} "
        f"intent={pred.intent_id} distance={pred.distance:.4f} top_k={pred.top_k}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
