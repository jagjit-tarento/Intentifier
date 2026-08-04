"""INIT-012 W1: open-place extract gold load-smoke (no exact-match floor)."""

from __future__ import annotations

import csv
from pathlib import Path

from intentifier.args import extract_args, load_arg_schemas

REPO_ROOT = Path(__file__).resolve().parents[2]
OPEN_PLACE = REPO_ROOT / "tests" / "fixtures" / "args_gold_open_place.tsv"
SCHEMAS_PATH = REPO_ROOT / "data" / "arg_schemas.yaml"


def _load_rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def test_args_gold_open_place_loads_and_extracts() -> None:
    assert OPEN_PLACE.is_file()
    rows = _load_rows(OPEN_PLACE)
    assert len(rows) >= 16
    bank = load_arg_schemas(SCHEMAS_PATH)
    for row in rows:
        assert row["utterance"].strip()
        assert row["intent_id"] in bank.intents
        result = extract_args(row["utterance"], row["intent_id"], bank, extract_engine="regex")
        assert result.intent_id == row["intent_id"]
        assert isinstance(result.args, dict)
