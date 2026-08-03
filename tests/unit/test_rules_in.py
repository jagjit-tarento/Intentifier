"""INIT-011 W3: Hinglish strong-rule synonym frames (not full IN suite exact)."""

from __future__ import annotations

from pathlib import Path

import pytest

from intentifier.args import extract_args, load_arg_schemas
from intentifier.args.schema import ArgSchemaBank

REPO = Path(__file__).resolve().parents[2]
SCHEMAS = REPO / "data" / "arg_schemas.yaml"
INTENTS = REPO / "data" / "intents.yaml"


@pytest.fixture(scope="module")
def bank() -> ArgSchemaBank:
    return load_arg_schemas(SCHEMAS, intents_path=INTENTS)


def test_navigate_le_chalo(bank: ArgSchemaBank) -> None:
    r = extract_args("le chalo Indiranagar", "navigate_direct", bank, extract_engine="regex")
    assert dict(r.args) == {"destination": "Indiranagar"}
    assert not r.missing_required


def test_navigate_chalo(bank: ArgSchemaBank) -> None:
    r = extract_args("chalo Cubbon Park", "navigate_direct", bank, extract_engine="regex")
    assert dict(r.args) == {"destination": "Cubbon Park"}


def test_navigate_mujhe_le_chalo(bank: ArgSchemaBank) -> None:
    r = extract_args("mujhe airport le chalo", "navigate_direct", bank, extract_engine="regex")
    assert dict(r.args) == {"destination": "airport"}


def test_navigate_asr_preserves_case(bank: ArgSchemaBank) -> None:
    r = extract_args("le chalo indiranagar", "navigate_direct", bank, extract_engine="regex")
    assert dict(r.args) == {"destination": "indiranagar"}


def test_distance_se_kitna_door(bank: ArgSchemaBank) -> None:
    r = extract_args("mysore se bangalore kitna door", "distance", bank, extract_engine="regex")
    assert dict(r.args) == {"origin": "Mysore", "destination": "Bangalore"}


def test_distance_se_kitna_door_hai(bank: ArgSchemaBank) -> None:
    r = extract_args(
        "bangalore se chennai kitna door hai", "distance", bank, extract_engine="regex"
    )
    assert dict(r.args) == {"origin": "Bangalore", "destination": "Chennai"}


def test_reminder_yaad_dilana_surface_time(bank: ArgSchemaBank) -> None:
    r = extract_args(
        "kal subah 7 baje yaad dilana call mom",
        "set_reminder",
        bank,
        extract_engine="regex",
    )
    assert dict(r.args) == {"task": "call mom", "time": "kal subah 7 baje"}
    assert not r.missing_required


def test_reminder_yaad_dilana_aaj_shaam_ko(bank: ArgSchemaBank) -> None:
    r = extract_args(
        "aaj shaam ko yaad dilana buy milk",
        "set_reminder",
        bank,
        extract_engine="regex",
    )
    assert dict(r.args) == {"task": "buy milk", "time": "aaj shaam"}
