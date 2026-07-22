"""Probe pick helpers (no network)."""

from __future__ import annotations

from pathlib import Path

import pytest

from intentifier.data.sentences import SentenceBank
from intentifier.probes import ProbeError, pick_by_index, pick_random


def _bank(tmp_path: Path, lines: list[str]) -> SentenceBank:
    path = tmp_path / "sentences.txt"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return SentenceBank.load(path)


def test_pick_by_index(tmp_path: Path) -> None:
    bank = _bank(tmp_path, ["alpha", "beta", "gamma"])
    assert pick_by_index(bank, 1) == "beta"


def test_pick_by_index_oob(tmp_path: Path) -> None:
    bank = _bank(tmp_path, ["alpha"])
    with pytest.raises(ProbeError, match="out of range"):
        pick_by_index(bank, 99)


def test_pick_empty_bank(tmp_path: Path) -> None:
    path = tmp_path / "empty.txt"
    path.write_text("# only comment\n\n", encoding="utf-8")
    bank = SentenceBank.load(path)
    with pytest.raises(ProbeError, match="empty"):
        pick_by_index(bank, 0)
    with pytest.raises(ProbeError, match="empty"):
        pick_random(bank, 1)


def test_pick_random_seed_reproducible(tmp_path: Path) -> None:
    bank = _bank(tmp_path, ["a", "b", "c", "d"])
    assert pick_random(bank, 42) == pick_random(bank, 42)
