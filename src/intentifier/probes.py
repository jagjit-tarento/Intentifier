"""Sentence-bank probe pick helpers (no Rich / Typer UI)."""

from __future__ import annotations

import random

from intentifier.data.sentences import SentenceBank


class ProbeError(ValueError):
    """Invalid index, seed, or empty sentence bank."""


def pick_by_index(bank: SentenceBank, index: int) -> str:
    """Return sentence at 0-based index."""
    if not bank.sentences:
        raise ProbeError(f"Sentence bank is empty: {bank.source_path}")
    if index < 0 or index >= len(bank):
        raise ProbeError(
            f"select index {index} out of range; valid 0..{len(bank) - 1} ({bank.source_path})"
        )
    return bank.sentences[index]


def pick_random(bank: SentenceBank, seed: int) -> str:
    """Return a seeded random sentence from the bank."""
    if not bank.sentences:
        raise ProbeError(f"Sentence bank is empty: {bank.source_path}")
    rng = random.Random(seed)
    return rng.choice(bank.sentences)
