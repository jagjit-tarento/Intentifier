"""Unit tests for IntentBank."""

from __future__ import annotations

from pathlib import Path

import pytest

from intentifier.data.intents import IntentBank, IntentDataError


def _write(path: Path, text: str) -> Path:
    path.write_text(text, encoding="utf-8")
    return path


def test_load_valid_intents(tmp_path: Path) -> None:
    path = _write(
        tmp_path / "intents.yaml",
        """
version: 1
intents:
  distance:
    description: "How far is a place."
    examples:
      - "How far is Mysore?"
      - "Distance to airport"
""",
    )
    bank = IntentBank.load(path)
    assert len(bank) == 1
    assert bank.intents["distance"].examples == (
        "How far is Mysore?",
        "Distance to airport",
    )


def test_duplicate_examples_deduped(tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
    path = _write(
        tmp_path / "intents.yaml",
        """
version: 1
intents:
  music_play:
    description: "Play music."
    examples:
      - "Play a song"
      - "Play a song"
      - "Play Believer"
""",
    )
    with caplog.at_level("WARNING"):
        bank = IntentBank.load(path)
    assert bank.intents["music_play"].examples == ("Play a song", "Play Believer")
    assert any("Duplicate example" in r.message for r in caplog.records)


def test_empty_examples_rejected(tmp_path: Path) -> None:
    path = _write(
        tmp_path / "intents.yaml",
        """
version: 1
intents:
  bad:
    description: "x"
    examples: []
""",
    )
    with pytest.raises(IntentDataError, match="non-empty examples"):
        IntentBank.load(path)


def test_invalid_intent_id_rejected(tmp_path: Path) -> None:
    path = _write(
        tmp_path / "intents.yaml",
        """
version: 1
intents:
  BadId:
    description: "x"
    examples:
      - "hi"
""",
    )
    with pytest.raises(IntentDataError, match="Invalid intent id"):
        IntentBank.load(path)


def test_missing_file_rejected(tmp_path: Path) -> None:
    with pytest.raises(IntentDataError, match="not found"):
        IntentBank.load(tmp_path / "missing.yaml")
