"""Unit tests for IntentBank (schema version 2)."""

from __future__ import annotations

from pathlib import Path

import pytest

from intentifier.data.intents import IntentBank, IntentDataError

REPO_ROOT = Path(__file__).resolve().parents[2]


def _write(path: Path, text: str) -> Path:
    path.write_text(text, encoding="utf-8")
    return path


def test_load_valid_v2_intents(tmp_path: Path) -> None:
    path = _write(
        tmp_path / "intents.yaml",
        """
version: 2
capabilities:
  navigation:
    description: "Nav"
    intents:
      distance:
        description: "How far is a place."
        examples:
          - "How far is Mysore?"
          - "Distance to airport"
""",
    )
    bank = IntentBank.load(path)
    assert bank.version == 2
    assert len(bank) == 1
    assert bank.capability_ids == ["navigation"]
    assert bank.intents["distance"].capability_id == "navigation"
    assert bank.capability_of("distance") == "navigation"
    assert bank.intents["distance"].examples == (
        "How far is Mysore?",
        "Distance to airport",
    )


def test_load_committed_bank() -> None:
    bank = IntentBank.load(REPO_ROOT / "data" / "intents.yaml")
    assert bank.version == 2
    assert len(bank.capabilities) == 17
    assert len(bank.intents) >= 63
    assert bank.capability_of("open_drive_settings") == "vehicle_settings"


def test_load_mini_fixture() -> None:
    bank = IntentBank.load(REPO_ROOT / "tests" / "fixtures" / "intents_mini.yaml")
    assert set(bank.intent_ids) == {"distance", "music_play", "locale_time"}
    assert bank.capability_of("music_play") == "media"


def test_reject_version_1(tmp_path: Path) -> None:
    path = _write(
        tmp_path / "intents.yaml",
        """
version: 1
intents:
  distance:
    description: "x"
    examples:
      - "hi"
""",
    )
    with pytest.raises(IntentDataError, match="version=1"):
        IntentBank.load(path)


def test_empty_capabilities_rejected(tmp_path: Path) -> None:
    path = _write(tmp_path / "intents.yaml", "version: 2\ncapabilities: {}\n")
    with pytest.raises(IntentDataError, match="capabilities must be a non-empty"):
        IntentBank.load(path)


def test_duplicate_intent_across_capabilities_rejected(tmp_path: Path) -> None:
    path = _write(
        tmp_path / "intents.yaml",
        """
version: 2
capabilities:
  navigation:
    description: "Nav"
    intents:
      distance:
        description: "a"
        examples: ["How far?"]
  places:
    description: "Places"
    intents:
      distance:
        description: "b"
        examples: ["Find place"]
""",
    )
    with pytest.raises(IntentDataError, match="Duplicate intent id"):
        IntentBank.load(path)


def test_invalid_capability_id_rejected(tmp_path: Path) -> None:
    path = _write(
        tmp_path / "intents.yaml",
        """
version: 2
capabilities:
  BadCap:
    description: "x"
    intents:
      distance:
        description: "x"
        examples: ["hi"]
""",
    )
    with pytest.raises(IntentDataError, match="Invalid capability id"):
        IntentBank.load(path)


def test_missing_capability_description_rejected(tmp_path: Path) -> None:
    path = _write(
        tmp_path / "intents.yaml",
        """
version: 2
capabilities:
  navigation:
    description: ""
    intents:
      distance:
        description: "x"
        examples: ["hi"]
""",
    )
    with pytest.raises(IntentDataError, match="Capability .* description"):
        IntentBank.load(path)


def test_duplicate_examples_deduped(tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
    path = _write(
        tmp_path / "intents.yaml",
        """
version: 2
capabilities:
  media:
    description: "Media"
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
version: 2
capabilities:
  media:
    description: "Media"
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
version: 2
capabilities:
  media:
    description: "Media"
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
