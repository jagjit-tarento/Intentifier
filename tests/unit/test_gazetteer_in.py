"""INIT-011 W2: place alias + honorific normalize."""

from __future__ import annotations

from pathlib import Path

from intentifier.args import extract_args, load_arg_schemas
from intentifier.args.gazetteer_in import (
    normalize_arg_value,
    normalize_filled_args,
    normalize_place_alias,
    strip_honorific,
)

SCHEMAS = Path(__file__).resolve().parents[2] / "data" / "arg_schemas.yaml"


def test_place_alias_bangalore() -> None:
    assert normalize_place_alias("bangalore") == "Bangalore"
    assert normalize_place_alias("Bengaluru") == "Bangalore"
    assert normalize_place_alias("Indiranagar") == "Indiranagar"


def test_place_alias_mumbai_mysore() -> None:
    assert normalize_place_alias("bombay") == "Mumbai"
    assert normalize_place_alias("mysuru") == "Mysore"


def test_strip_honorific_ji() -> None:
    assert strip_honorific("Neha ji") == "Neha"
    assert strip_honorific("+91 98765 43210") == "+91 98765 43210"


def test_normalize_filled_contact_and_location() -> None:
    out = normalize_filled_args({"contact": "Neha ji", "location": "mumbai"})
    assert out == {"contact": "Neha", "location": "Mumbai"}


def test_extract_normalizes_en_bangalore_distance() -> None:
    bank = load_arg_schemas(SCHEMAS)
    result = extract_args(
        "What is the distance from Bangalore to Chennai?",
        "distance",
        bank,
        extract_engine="regex",
    )
    assert result.args["origin"] == "Bangalore"
    assert result.args["destination"] == "Chennai"


def test_extract_strips_contact_ji() -> None:
    bank = load_arg_schemas(SCHEMAS)
    result = extract_args("call Neha ji", "make_call", bank, extract_engine="regex")
    assert result.args == {"contact": "Neha"}


def test_normalize_arg_value_contact() -> None:
    assert normalize_arg_value("contact", "Amit sir") == "Amit"
