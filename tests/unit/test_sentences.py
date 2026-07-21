"""Unit tests for SentenceBank."""

from __future__ import annotations

from pathlib import Path

import pytest

from intentifier.data.sentences import SentenceBank, SentenceDataError


def test_load_skips_blank_and_comments(tmp_path: Path) -> None:
    path = tmp_path / "sentences.txt"
    path.write_text(
        "# comment\n\nHello world\n  \n# another\nSecond line\n",
        encoding="utf-8",
    )
    bank = SentenceBank.load(path)
    assert list(bank.sentences) == ["Hello world", "Second line"]
    assert len(bank) == 2


def test_missing_file_rejected(tmp_path: Path) -> None:
    with pytest.raises(SentenceDataError, match="not found"):
        SentenceBank.load(tmp_path / "missing.txt")
