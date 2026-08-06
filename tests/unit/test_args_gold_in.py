"""INIT-011 W1: IN extract gold load-smoke (no exact-match floor)."""

from __future__ import annotations

import csv
from pathlib import Path

from intentifier.args import extract_args, load_arg_schemas

REPO_ROOT = Path(__file__).resolve().parents[2]
CLEAN_IN = REPO_ROOT / "tests" / "fixtures" / "args_gold_in.tsv"
ASR_IN = REPO_ROOT / "tests" / "fixtures" / "args_gold_asr_in.tsv"
SCHEMAS_PATH = REPO_ROOT / "data" / "arg_schemas.yaml"


def _load_rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def test_args_gold_in_loads_and_extracts() -> None:
    assert CLEAN_IN.is_file()
    rows = _load_rows(CLEAN_IN)
    assert len(rows) >= 20
    bank = load_arg_schemas(SCHEMAS_PATH)
    for row in rows:
        assert row["utterance"].strip()
        assert row["intent_id"] in bank.intents
        result = extract_args(row["utterance"], row["intent_id"], bank, extract_engine="regex")
        assert result.intent_id == row["intent_id"]
        assert isinstance(result.args, dict)


def test_args_gold_asr_in_loads_and_extracts() -> None:
    assert ASR_IN.is_file()
    rows = _load_rows(ASR_IN)
    assert len(rows) >= 12
    bank = load_arg_schemas(SCHEMAS_PATH)
    for row in rows:
        assert row["utterance"].strip()
        assert row["intent_id"] in bank.intents
        result = extract_args(row["utterance"], row["intent_id"], bank, extract_engine="regex")
        assert result.intent_id == row["intent_id"]
        assert isinstance(result.args, dict)
