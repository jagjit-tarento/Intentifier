"""S4 floors for type-based extract platform (INIT-008 W3)."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from intentifier.args import extract_args, load_arg_schemas
from intentifier.args.extract import STRENGTH_DEFAULT_WEAK
from intentifier.data.intents import IntentBank

REPO_ROOT = Path(__file__).resolve().parents[2]
GOLD_PATH = REPO_ROOT / "tests" / "fixtures" / "args_gold.tsv"
SCHEMAS_PATH = REPO_ROOT / "data" / "arg_schemas.yaml"
INTENTS_PATH = REPO_ROOT / "data" / "intents.yaml"

NON_DEFAULT_FLOOR = 0.60
NON_DEFAULT_MIN_COUNT = 19
COMPLETENESS_FLOOR = 0.70


def test_s4_non_default_majority() -> None:
    schemas = load_arg_schemas(SCHEMAS_PATH, intents_path=INTENTS_PATH)
    bank = IntentBank.load(INTENTS_PATH)
    gold_by_intent: dict[str, list[str]] = {}
    with GOLD_PATH.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            gold_by_intent.setdefault(row["intent_id"], []).append(row["utterance"])

    non_default = 0
    bearing = 0
    for intent_id, schema in schemas.intents.items():
        if not schema.args:
            continue
        bearing += 1
        probes = gold_by_intent.get(intent_id) or [bank.intents[intent_id].examples[0]]
        if any(
            extract_args(utt, intent_id, schemas).rule_strength > STRENGTH_DEFAULT_WEAK
            for utt in probes
        ):
            non_default += 1

    rate = non_default / bearing
    assert bearing >= 37
    assert non_default >= NON_DEFAULT_MIN_COUNT
    assert rate >= NON_DEFAULT_FLOOR, (
        f"non-default {non_default}/{bearing}={rate:.1%} < {NON_DEFAULT_FLOOR:.0%}"
    )


def test_s4_gold_completeness() -> None:
    schemas = load_arg_schemas(SCHEMAS_PATH, intents_path=INTENTS_PATH)
    expected_fill = 0
    complete = 0
    with GOLD_PATH.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            exp_args = json.loads(row["args_json"] or "{}")
            if not exp_args:
                continue
            expected_fill += 1
            exp_miss = tuple(p for p in (row["missing_required"] or "").split(";") if p)
            result = extract_args(row["utterance"], row["intent_id"], schemas)
            if not exp_miss and result.args == exp_args and not result.missing_required:
                complete += 1

    assert expected_fill > 0
    rate = complete / expected_fill
    assert rate >= COMPLETENESS_FLOOR, (
        f"completeness {complete}/{expected_fill}={rate:.1%} < {COMPLETENESS_FLOOR:.0%}"
    )
