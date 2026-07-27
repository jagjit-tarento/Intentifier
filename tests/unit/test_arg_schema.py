"""Unit tests for arg schema load (INIT-INTENTIFIER-006 W1)."""

from __future__ import annotations

from pathlib import Path

import pytest

from intentifier.args import (
    SLICE_INTENT_IDS,
    ArgSchemaError,
    ArgsResult,
    load_arg_schemas,
)
from intentifier.data.intents import IntentBank

REPO_ROOT = Path(__file__).resolve().parents[2]

VALID_MINIMAL = """
version: 1
intents:
  navigate_direct:
    cara_action: navigation.navigate
    args:
      destination:
        type: place
        required: true
      origin:
        type: place
        required: false
        omit: true
    constraints: []
  distance:
    cara_action: navigation.distance
    args:
      destination:
        type: place
        required: true
      origin:
        type: place
        required: false
      mode:
        type: enum
        required: false
        values: [drive, walk, cycle, transit]
    constraints: []
  set_reminder:
    cara_action: reminders.set
    args:
      task:
        type: text
        required: true
      time:
        type: clock_or_datetime
        required: false
      delay:
        type: duration
        required: false
    constraints:
      - xor: [time, delay]
"""


def _write(path: Path, text: str) -> Path:
    path.write_text(text, encoding="utf-8")
    return path


def test_args_result_importable() -> None:
    result = ArgsResult(
        intent_id="distance",
        cara_action="navigation.distance",
        args={"destination": "Mysore"},
        missing_required=(),
    )
    assert result.unused_spans == ()
    assert result.args["destination"] == "Mysore"


def test_load_promoted_arg_schemas() -> None:
    bank = load_arg_schemas(REPO_ROOT / "data" / "arg_schemas.yaml")
    assert bank.version == 1
    assert set(bank.intents) == SLICE_INTENT_IDS

    nav = bank.for_intent("navigate_direct")
    assert nav.cara_action == "navigation.navigate"
    assert nav.args["destination"].required is True
    assert nav.args["origin"].omit is True

    dist = bank.for_intent("distance")
    assert dist.cara_action == "navigation.distance"
    assert dist.args["mode"].type == "enum"
    assert dist.args["mode"].values == ("drive", "walk", "cycle", "transit")

    rem = bank.for_intent("set_reminder")
    assert rem.cara_action == "reminders.set"
    assert rem.xor_groups == (("time", "delay"),)


def test_load_valid_tmp(tmp_path: Path) -> None:
    path = _write(tmp_path / "arg_schemas.yaml", VALID_MINIMAL)
    bank = load_arg_schemas(path)
    assert len(bank.intents) == 3
    assert bank.source_path == path


def test_slice_ids_in_intent_bank() -> None:
    intents = IntentBank.load(REPO_ROOT / "data" / "intents.yaml")
    missing = SLICE_INTENT_IDS - set(intents.intent_ids)
    assert not missing, f"slice intents missing from bank: {sorted(missing)}"


def test_reject_missing_file(tmp_path: Path) -> None:
    with pytest.raises(ArgSchemaError, match="not found"):
        load_arg_schemas(tmp_path / "missing.yaml")


def test_reject_bad_version(tmp_path: Path) -> None:
    path = _write(
        tmp_path / "bad.yaml",
        VALID_MINIMAL.replace("version: 1", "version: 2", 1),
    )
    with pytest.raises(ArgSchemaError, match="version"):
        load_arg_schemas(path)


def test_reject_missing_cara_action(tmp_path: Path) -> None:
    text = """
version: 1
intents:
  navigate_direct:
    args:
      destination:
        type: place
        required: true
    constraints: []
  distance:
    cara_action: navigation.distance
    args:
      destination:
        type: place
        required: true
    constraints: []
  set_reminder:
    cara_action: reminders.set
    args:
      task:
        type: text
        required: true
      time:
        type: clock_or_datetime
        required: false
      delay:
        type: duration
        required: false
    constraints:
      - xor: [time, delay]
"""
    path = _write(tmp_path / "bad.yaml", text)
    with pytest.raises(ArgSchemaError, match="cara_action"):
        load_arg_schemas(path)


def test_reject_empty_intents(tmp_path: Path) -> None:
    path = _write(
        tmp_path / "bad.yaml",
        "version: 1\nintents: {}\n",
    )
    with pytest.raises(ArgSchemaError, match="intents"):
        load_arg_schemas(path)


def test_reject_enum_without_values(tmp_path: Path) -> None:
    text = VALID_MINIMAL.replace(
        "        values: [drive, walk, cycle, transit]\n",
        "",
        1,
    )
    path = _write(tmp_path / "bad.yaml", text)
    with pytest.raises(ArgSchemaError, match="values"):
        load_arg_schemas(path)


def test_reject_xor_unknown_arg(tmp_path: Path) -> None:
    text = VALID_MINIMAL.replace(
        "- xor: [time, delay]",
        "- xor: [time, when]",
        1,
    )
    path = _write(tmp_path / "bad.yaml", text)
    with pytest.raises(ArgSchemaError, match="unknown arg"):
        load_arg_schemas(path)


def test_reject_extra_intent(tmp_path: Path) -> None:
    text = (
        VALID_MINIMAL
        + """
  music_play:
    cara_action: media.play
    args:
      query:
        type: text
        required: true
    constraints: []
"""
    )
    path = _write(tmp_path / "bad.yaml", text)
    with pytest.raises(ArgSchemaError, match="exactly"):
        load_arg_schemas(path)


def test_reject_missing_slice_intent(tmp_path: Path) -> None:
    text = """
version: 1
intents:
  navigate_direct:
    cara_action: navigation.navigate
    args:
      destination:
        type: place
        required: true
    constraints: []
  distance:
    cara_action: navigation.distance
    args:
      destination:
        type: place
        required: true
    constraints: []
"""
    path = _write(tmp_path / "bad.yaml", text)
    with pytest.raises(ArgSchemaError, match="exactly"):
        load_arg_schemas(path)


def test_for_intent_unknown() -> None:
    bank = load_arg_schemas(REPO_ROOT / "data" / "arg_schemas.yaml")
    with pytest.raises(ArgSchemaError, match="No arg schema"):
        bank.for_intent("music_play")
