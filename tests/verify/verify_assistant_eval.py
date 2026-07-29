"""Skip-or-pass MiniLM remeasure of assistant_eval floors (INIT-008 W2)."""

from __future__ import annotations

import os
import sys
from pathlib import Path

from intentifier.classify import ClassifyError
from intentifier.config import ConfigError, Settings
from intentifier.embedders.hf import HfEmbedder
from intentifier.eval.assistant_suite import load_assistant_eval, run_suite_classify

REPO_ROOT = Path(__file__).resolve().parents[2]
FIXTURE = REPO_ROOT / "tests" / "fixtures" / "assistant_eval.tsv"

# Locked Implementation-Plan W2 S3 floors.
INTENT_FLOOR = 0.90
CAPABILITY_FLOOR = 0.92


def _hf_enabled(settings: Settings) -> bool:
    verify_hf_env = os.environ.get("VERIFY_HF")
    if verify_hf_env is not None:
        return verify_hf_env.strip() not in {"0", "false", "False", "no", "NO"}
    return settings.verify_hf


def _resolve(path: Path) -> Path:
    return path if path.is_absolute() else REPO_ROOT / path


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

    if not _hf_enabled(settings):
        print("SKIP verify_assistant_eval (VERIFY_HF=0)")
        return 0

    if not FIXTURE.is_file():
        print(f"FAIL: missing fixture {FIXTURE}", file=sys.stderr)
        return 1

    intents_path = _resolve(settings.intents_path)
    artifacts_dir = _resolve(settings.artifacts_dir)

    try:
        rows = load_assistant_eval(FIXTURE)
        embedder = HfEmbedder(settings.embedding_model)
        _preds, metrics = run_suite_classify(
            rows,
            settings=settings,
            artifacts_dir=artifacts_dir,
            intents_path=intents_path,
            embedder=embedder,
        )
    except (ConfigError, ClassifyError, OSError, ValueError, ImportError, FileNotFoundError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1

    print(
        f"assistant_eval n={metrics.n} intent_top1={metrics.intent_top1:.1%} "
        f"capability_top1={metrics.capability_top1:.1%} "
        f"floors intent>={INTENT_FLOOR:.0%} cap>={CAPABILITY_FLOOR:.0%}"
    )

    if metrics.intent_top1 < INTENT_FLOOR:
        print(
            f"FAIL: intent top-1 {metrics.intent_top1:.1%} < floor {INTENT_FLOOR:.0%}",
            file=sys.stderr,
        )
        return 1
    if metrics.capability_top1 < CAPABILITY_FLOOR:
        print(
            f"FAIL: capability top-1 {metrics.capability_top1:.1%} < floor {CAPABILITY_FLOOR:.0%}",
            file=sys.stderr,
        )
        return 1

    print(
        f"PASS verify_assistant_eval intent={metrics.intent_top1:.1%} "
        f"capability={metrics.capability_top1:.1%}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
