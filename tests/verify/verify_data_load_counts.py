"""Verify intent and sentence bank load counts from committed data."""

from __future__ import annotations

import sys
from pathlib import Path

from intentifier.config import ConfigError, Settings
from intentifier.data import IntentBank, IntentDataError, SentenceBank, SentenceDataError

REPO_ROOT = Path(__file__).resolve().parents[2]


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
        intents_path = (
            settings.intents_path
            if settings.intents_path.is_absolute()
            else REPO_ROOT / settings.intents_path
        )
        sentences_path = (
            settings.sentences_path
            if settings.sentences_path.is_absolute()
            else REPO_ROOT / settings.sentences_path
        )
        intents = IntentBank.load(intents_path)
        sentences = SentenceBank.load(sentences_path)
    except (ConfigError, IntentDataError, SentenceDataError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1

    print(f"intents={len(intents)} path={intents_path}")
    print(f"sentences={len(sentences)} path={sentences_path}")
    print("PASS verify_data_load_counts")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
