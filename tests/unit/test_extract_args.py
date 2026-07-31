"""Unit tests for extract_args vs gold (INIT-INTENTIFIER-007 W2)."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import pytest

from intentifier.args import ArgSchemaError, extract_args, load_arg_schemas
from intentifier.args.extract import (
    STRENGTH_DEFAULT_WEAK,
    STRENGTH_STRONG_COMPLETE,
    STRENGTH_STRONG_INCOMPLETE,
    STRENGTH_ZERO_ARG,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
GOLD_PATH = REPO_ROOT / "tests" / "fixtures" / "args_gold.tsv"
ASR_GOLD_PATH = REPO_ROOT / "tests" / "fixtures" / "args_gold_asr.tsv"
SCHEMAS_PATH = REPO_ROOT / "data" / "arg_schemas.yaml"


def _load_gold_rows() -> list[tuple[str, str, str, str]]:
    rows: list[tuple[str, str, str, str]] = []
    with GOLD_PATH.open(encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        for row in reader:
            rows.append(
                (
                    row["utterance"],
                    row["intent_id"],
                    row["args_json"] or "{}",
                    row["missing_required"] or "",
                )
            )
    return rows


GOLD_ROWS = _load_gold_rows()


@pytest.fixture(scope="module")
def schema_bank():
    return load_arg_schemas(SCHEMAS_PATH)


@pytest.mark.parametrize(
    "utterance,intent_id,args_json,missing",
    GOLD_ROWS,
    ids=[f"{r[1]}:{i}" for i, r in enumerate(GOLD_ROWS)],
)
def test_extract_matches_gold(
    schema_bank,
    utterance: str,
    intent_id: str,
    args_json: str,
    missing: str,
) -> None:
    result = extract_args(utterance, intent_id, schema_bank, extract_engine="regex")
    assert result.args == json.loads(args_json)
    expected_missing = tuple(p for p in missing.split(";") if p)
    assert result.missing_required == expected_missing
    assert result.cara_action == schema_bank.for_intent(intent_id).cara_action
    assert result.intent_id == intent_id


def test_unknown_intent_raises(schema_bank) -> None:
    with pytest.raises(ArgSchemaError):
        extract_args("hello", "not_an_intent", schema_bank)


def test_gold_fixture_expanded() -> None:
    # 60 slice + ≥10 zero-arg + ≥5 weak nonempty
    assert len(GOLD_ROWS) >= 75


def test_zero_arg_strength(schema_bank) -> None:
    result = extract_args("Pause the music", "pause_media", schema_bank)
    assert result.args == {}
    assert result.missing_required == ()
    assert result.rule_strength == STRENGTH_ZERO_ARG


def test_default_weak_strength(schema_bank) -> None:
    # No type cue → still empty default weak
    result = extract_args("Cancel my reminder", "cancel_reminder", schema_bank)
    assert result.args == {}
    assert result.rule_strength == STRENGTH_DEFAULT_WEAK


def test_type_platform_complete_strength(schema_bank) -> None:
    result = extract_args("Set volume to fifty", "set_volume", schema_bank)
    assert result.args == {"level": "50"}
    assert result.missing_required == ()
    assert result.rule_strength == STRENGTH_STRONG_COMPLETE


def test_strong_complete_strength(schema_bank) -> None:
    result = extract_args("How far is Mysore?", "distance", schema_bank)
    assert result.missing_required == ()
    assert result.rule_strength == STRENGTH_STRONG_COMPLETE


def test_strong_incomplete_strength(schema_bank) -> None:
    result = extract_args("Remind me to drink water", "set_reminder", schema_bank)
    assert result.missing_required == ("time", "delay")
    assert result.rule_strength == STRENGTH_STRONG_INCOMPLETE


def test_every_bank_intent_extracts(schema_bank) -> None:
    for intent_id in schema_bank.intents:
        result = extract_args("probe", intent_id, schema_bank)
        assert result.intent_id == intent_id
        assert 0.0 <= result.rule_strength <= 1.0


def test_asr_gold_loads_and_extracts(schema_bank) -> None:
    """INIT-010 W1: ASR fixture smoke — no exact-match floor."""
    assert ASR_GOLD_PATH.is_file()
    with ASR_GOLD_PATH.open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh, delimiter="\t"))
    assert len(rows) >= 30
    for row in rows:
        result = extract_args(
            row["utterance"], row["intent_id"], schema_bank, extract_engine="regex"
        )
        assert result.intent_id == row["intent_id"]
        assert isinstance(result.args, dict)
