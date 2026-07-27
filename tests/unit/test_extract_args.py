"""Unit tests for extract_args vs gold (INIT-INTENTIFIER-006 W2)."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import pytest

from intentifier.args import ArgSchemaError, extract_args, load_arg_schemas

REPO_ROOT = Path(__file__).resolve().parents[2]
GOLD_PATH = REPO_ROOT / "tests" / "fixtures" / "args_gold.tsv"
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
    result = extract_args(utterance, intent_id, schema_bank)
    assert result.args == json.loads(args_json)
    expected_missing = tuple(p for p in missing.split(";") if p)
    assert result.missing_required == expected_missing
    assert result.cara_action == schema_bank.for_intent(intent_id).cara_action
    assert result.intent_id == intent_id


def test_unknown_intent_raises(schema_bank) -> None:
    with pytest.raises(ArgSchemaError):
        extract_args("hello", "music_play", schema_bank)


def test_gold_fixture_has_sixty_rows() -> None:
    assert len(GOLD_ROWS) == 60
