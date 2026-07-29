"""Unit tests for assistant_eval TSV load (INIT-008 W1)."""

from __future__ import annotations

from pathlib import Path

import pytest

from intentifier.data.intents import IntentBank
from intentifier.eval.assistant_suite import (
    REQUIRED_COLUMNS,
    capability_coverage,
    load_assistant_eval,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
FIXTURE = REPO_ROOT / "tests" / "fixtures" / "assistant_eval.tsv"
INTENTS = REPO_ROOT / "data" / "intents.yaml"

REGRESSION_ANCHORS = (
    ("fruit", "out_of_scope"),
    ("volume to 50", "set_volume"),
    ("Tesla", "places_search_text"),
    ("church street", "distance"),
)


def test_assistant_eval_header_and_size() -> None:
    rows = load_assistant_eval(FIXTURE)
    assert len(rows) >= 40
    assert list(REQUIRED_COLUMNS) == [
        "utterance",
        "expected_capability",
        "expected_intent",
        "args_json",
        "missing_required",
        "route_class",
    ]


def test_assistant_eval_covers_every_capability() -> None:
    bank = IntentBank.load(INTENTS)
    rows = load_assistant_eval(FIXTURE)
    covered = capability_coverage(rows)
    missing = set(bank.capability_ids) - covered
    assert not missing, f"suite missing capabilities: {sorted(missing)}"


def test_assistant_eval_gold_matches_bank() -> None:
    bank = IntentBank.load(INTENTS)
    rows = load_assistant_eval(FIXTURE)
    for row in rows:
        intent = bank.intents.get(row.expected_intent)
        assert intent is not None, f"unknown intent {row.expected_intent!r} L{row.line_no}"
        assert intent.capability_id == row.expected_capability, (
            f"{row.expected_intent}: bank cap={intent.capability_id!r} "
            f"gold={row.expected_capability!r} L{row.line_no}"
        )


def test_assistant_eval_regression_anchors() -> None:
    rows = load_assistant_eval(FIXTURE)
    for needle, intent_id in REGRESSION_ANCHORS:
        hits = [r for r in rows if needle.lower() in r.utterance.lower()]
        assert hits, f"missing regression anchor containing {needle!r}"
        assert any(r.expected_intent == intent_id for r in hits), (
            f"anchor {needle!r} expected intent {intent_id!r}, "
            f"got {[r.expected_intent for r in hits]}"
        )


def test_load_rejects_bad_header(tmp_path: Path) -> None:
    path = tmp_path / "bad.tsv"
    path.write_text("utterance\texpected_intent\nhello\tdistance\n", encoding="utf-8")
    with pytest.raises(ValueError, match="header mismatch"):
        load_assistant_eval(path)


def test_load_skips_comments(tmp_path: Path) -> None:
    path = tmp_path / "ok.tsv"
    path.write_text(
        "\n".join(
            [
                "# comment",
                "\t".join(REQUIRED_COLUMNS),
                "How far?\tnavigation\tdistance\t{}\t-\t-",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    rows = load_assistant_eval(path)
    assert len(rows) == 1
    assert rows[0].expected_intent == "distance"
    assert rows[0].route_class == ""
