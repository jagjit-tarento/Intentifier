"""Unit tests for arg schema load (INIT-INTENTIFIER-007 W1 full-bank).

Partial YAML fixtures pass ``intent_ids=`` so parity does not require a full bank file.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from intentifier.args import (
    SLICE_INTENT_IDS,
    ArgSchemaError,
    ArgsResult,
    assert_arg_schema_parity,
    load_arg_schemas,
)
from intentifier.data.intents import IntentBank

REPO_ROOT = Path(__file__).resolve().parents[2]

# Three-intent fixture set (parity override for tmp files)
FIXTURE_IDS = frozenset({"navigate_direct", "distance", "set_reminder"})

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


def _load_fixture(path: Path):
    return load_arg_schemas(path, intent_ids=FIXTURE_IDS)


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
    intents = IntentBank.load(REPO_ROOT / "data" / "intents.yaml")
    assert bank.version == 1
    assert set(bank.intents) == set(intents.intent_ids)
    assert len(bank.intents) == 63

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

    pause = bank.for_intent("pause_media")
    assert pause.args == {}
    assert pause.cara_action

    vol = bank.for_intent("set_volume")
    assert vol.args["level"].type == "number"
    assert vol.args["level"].required is True


def test_load_valid_tmp(tmp_path: Path) -> None:
    path = _write(tmp_path / "arg_schemas.yaml", VALID_MINIMAL)
    bank = _load_fixture(path)
    assert len(bank.intents) == 3
    assert bank.source_path == path


def test_slice_ids_in_intent_bank() -> None:
    intents = IntentBank.load(REPO_ROOT / "data" / "intents.yaml")
    missing = SLICE_INTENT_IDS - set(intents.intent_ids)
    assert not missing, f"slice intents missing from bank: {sorted(missing)}"


def test_assert_parity_helper() -> None:
    assert_arg_schema_parity({"a", "b"}, {"b", "a"})
    with pytest.raises(ArgSchemaError, match="missing"):
        assert_arg_schema_parity({"a"}, {"a", "b"})
    with pytest.raises(ArgSchemaError, match="extra"):
        assert_arg_schema_parity({"a", "b"}, {"a"})


def test_reject_missing_file(tmp_path: Path) -> None:
    with pytest.raises(ArgSchemaError, match="not found"):
        load_arg_schemas(tmp_path / "missing.yaml", intent_ids=FIXTURE_IDS)


def test_reject_bad_version(tmp_path: Path) -> None:
    path = _write(
        tmp_path / "bad.yaml",
        VALID_MINIMAL.replace("version: 1", "version: 2", 1),
    )
    with pytest.raises(ArgSchemaError, match="version"):
        _load_fixture(path)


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
        _load_fixture(path)


def test_reject_empty_intents(tmp_path: Path) -> None:
    path = _write(
        tmp_path / "bad.yaml",
        "version: 1\nintents: {}\n",
    )
    with pytest.raises(ArgSchemaError, match="intents"):
        load_arg_schemas(path, intent_ids=FIXTURE_IDS)


def test_reject_enum_without_values(tmp_path: Path) -> None:
    text = VALID_MINIMAL.replace(
        "        values: [drive, walk, cycle, transit]\n",
        "",
        1,
    )
    path = _write(tmp_path / "bad.yaml", text)
    with pytest.raises(ArgSchemaError, match="values"):
        _load_fixture(path)


def test_reject_xor_unknown_arg(tmp_path: Path) -> None:
    text = VALID_MINIMAL.replace(
        "- xor: [time, delay]",
        "- xor: [time, when]",
        1,
    )
    path = _write(tmp_path / "bad.yaml", text)
    with pytest.raises(ArgSchemaError, match="unknown arg"):
        _load_fixture(path)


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
    with pytest.raises(ArgSchemaError, match="extra"):
        _load_fixture(path)


def test_reject_missing_bank_intent(tmp_path: Path) -> None:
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
    with pytest.raises(ArgSchemaError, match="missing"):
        _load_fixture(path)


def test_load_zero_arg_and_number(tmp_path: Path) -> None:
    text = """
version: 1
intents:
  pause_media:
    cara_action: media.pause_media
    args: {}
    constraints: []
  set_volume:
    cara_action: media.set_volume
    args:
      level:
        type: number
        required: true
    constraints: []
"""
    path = _write(tmp_path / "tiny.yaml", text)
    bank = load_arg_schemas(path, intent_ids={"pause_media", "set_volume"})
    assert bank.for_intent("pause_media").args == {}
    assert bank.for_intent("set_volume").args["level"].type == "number"


def test_for_intent_unknown() -> None:
    bank = load_arg_schemas(REPO_ROOT / "data" / "arg_schemas.yaml")
    with pytest.raises(ArgSchemaError, match="No arg schema"):
        bank.for_intent("not_an_intent")
