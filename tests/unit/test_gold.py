"""Unit tests for gold TSV loader."""

from __future__ import annotations

from pathlib import Path

import pytest

from intentifier.data.gold import GoldDataError, GoldMap


def test_load_gold_roundtrip(tmp_path: Path) -> None:
    path = tmp_path / "gold.tsv"
    path.write_text(
        "# comment\nHow far is Mysore from here?\tdistance\n\nPlay a song\tmusic_play\n",
        encoding="utf-8",
    )
    gold = GoldMap.load(path)
    assert len(gold) == 2
    assert gold.get("How far is Mysore from here?") == "distance"
    assert gold.get("  Play a song  ") == "music_play"
    assert gold.get("unknown") is None


def test_duplicate_sentence_rejected(tmp_path: Path) -> None:
    path = tmp_path / "gold.tsv"
    path.write_text("a\tx\na\ty\n", encoding="utf-8")
    with pytest.raises(GoldDataError, match="duplicate"):
        GoldMap.load(path)


def test_missing_tab_rejected(tmp_path: Path) -> None:
    path = tmp_path / "gold.tsv"
    path.write_text("no-tab-here\n", encoding="utf-8")
    with pytest.raises(GoldDataError, match="sentence"):
        GoldMap.load(path)


def test_missing_file_rejected(tmp_path: Path) -> None:
    with pytest.raises(GoldDataError, match="not found"):
        GoldMap.load(tmp_path / "missing.tsv")
