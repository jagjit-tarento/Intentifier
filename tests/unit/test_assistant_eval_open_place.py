"""Unit tests for assistant_eval_open_place TSV load (INIT-012 W1)."""

from __future__ import annotations

from pathlib import Path

from intentifier.data.intents import IntentBank
from intentifier.eval.assistant_suite import REQUIRED_COLUMNS, load_assistant_eval

REPO_ROOT = Path(__file__).resolve().parents[2]
FIXTURE = REPO_ROOT / "tests" / "fixtures" / "assistant_eval_open_place.tsv"
INTENTS = REPO_ROOT / "data" / "intents.yaml"

# Implementation-Plan W1 minimum coverage.
REQUIRED_INTENTS = frozenset(
    {
        "places_search_text",
        "places_search_type",
    }
)
NAV_CONFUSABLE = frozenset({"navigate_direct", "navigate_with_stops"})


def test_assistant_eval_open_place_header_and_size() -> None:
    rows = load_assistant_eval(FIXTURE)
    assert len(rows) >= 15
    assert list(REQUIRED_COLUMNS) == [
        "utterance",
        "expected_capability",
        "expected_intent",
        "args_json",
        "missing_required",
        "route_class",
    ]


def test_assistant_eval_open_place_covers_places_and_nav() -> None:
    rows = load_assistant_eval(FIXTURE)
    covered = {row.expected_intent for row in rows}
    missing = REQUIRED_INTENTS - covered
    assert not missing, f"open-place suite missing intents: {sorted(missing)}"
    assert covered & NAV_CONFUSABLE, "open-place suite needs ≥1 nav confusable intent"


def test_assistant_eval_open_place_gold_matches_bank() -> None:
    bank = IntentBank.load(INTENTS)
    rows = load_assistant_eval(FIXTURE)
    for row in rows:
        intent = bank.intents.get(row.expected_intent)
        assert intent is not None, f"unknown intent {row.expected_intent!r} L{row.line_no}"
        assert intent.capability_id == row.expected_capability, (
            f"{row.expected_intent}: bank cap={intent.capability_id!r} "
            f"gold={row.expected_capability!r} L{row.line_no}"
        )


def test_assistant_eval_open_place_latin_only() -> None:
    rows = load_assistant_eval(FIXTURE)
    for row in rows:
        assert row.utterance.isascii(), f"non-Latin utterance L{row.line_no}: {row.utterance!r}"
