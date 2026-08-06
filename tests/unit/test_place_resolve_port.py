"""INIT-012 W2: PlaceResolvePort Fake 0/1/N + extract hook."""

from __future__ import annotations

from pathlib import Path

import pytest

from intentifier.args import extract_args, load_arg_schemas
from intentifier.config import ConfigError, Settings
from intentifier.place_resolve import (
    FakePlaceResolvePort,
    apply_place_resolve,
    build_place_resolve_port,
)
from intentifier.place_resolve.aliases import PLACE_ALIASES_UNIQUE
from intentifier.place_resolve.base import STATUS_AMBIGUOUS, STATUS_NONE, STATUS_UNIQUE
from intentifier.response import format_ask_message

SCHEMAS = Path(__file__).resolve().parents[2] / "data" / "arg_schemas.yaml"
HF_ENV = """EMBEDDER=hf
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
COMPARISON_METHOD=cosine_distance
INTENTS_PATH=data/intents.yaml
SENTENCES_PATH=data/sentences.txt
"""


def test_alias_table_meets_floor() -> None:
    assert len(PLACE_ALIASES_UNIQUE) >= 50
    port = FakePlaceResolvePort()
    assert port.alias_count >= 50


def test_fake_resolve_unique_bangalore() -> None:
    port = FakePlaceResolvePort()
    result = port.resolve("bengaluru")
    assert result.status == STATUS_UNIQUE
    assert result.canonical == "Bangalore"
    assert port.call_count == 1


def test_fake_resolve_none() -> None:
    port = FakePlaceResolvePort()
    result = port.resolve("Some Unknown POI")
    assert result.status == STATUS_NONE
    assert result.canonical is None


def test_fake_resolve_ambiguous_gandhi_nagar() -> None:
    port = FakePlaceResolvePort()
    result = port.resolve("Gandhi Nagar")
    assert result.status == STATUS_AMBIGUOUS
    assert len(result.candidates) >= 2
    assert all("(" in c for c in result.candidates)


def test_apply_place_resolve_n_removes_arg() -> None:
    filled, cands = apply_place_resolve(
        {"destination": "Gandhi Nagar"},
        FakePlaceResolvePort(),
    )
    assert "destination" not in filled
    assert len(cands) >= 2


def test_apply_place_resolve_unique() -> None:
    filled, cands = apply_place_resolve(
        {"destination": "bombay"},
        FakePlaceResolvePort(),
    )
    assert filled["destination"] == "Mumbai"
    assert cands == ()


def test_extract_ambiguous_destination_asks() -> None:
    bank = load_arg_schemas(SCHEMAS)
    result = extract_args(
        "Navigate me to Gandhi Nagar",
        "navigate_direct",
        bank,
        extract_engine="regex",
    )
    assert "destination" in result.missing_required
    assert len(result.place_candidates) >= 2
    msg = format_ask_message(result.missing_required, result.place_candidates)
    assert "did you mean:" in msg
    assert "Bengaluru" in msg or "Delhi" in msg


def test_extract_unique_still_bangalore() -> None:
    bank = load_arg_schemas(SCHEMAS)
    result = extract_args(
        "What is the distance from Bangalore to Chennai?",
        "distance",
        bank,
        extract_engine="regex",
    )
    assert result.args["origin"] == "Bangalore"
    assert result.args["destination"] == "Chennai"
    assert result.place_candidates == ()


def test_build_place_resolve_port_fake(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("PLACE_RESOLVE_PORT", raising=False)
    env = tmp_path / ".env"
    env.write_text(HF_ENV + "PLACE_RESOLVE_PORT=fake\n", encoding="utf-8")
    settings = Settings.load(env)
    port = build_place_resolve_port(settings)
    assert isinstance(port, FakePlaceResolvePort)


def test_bad_place_resolve_port_rejected(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("PLACE_RESOLVE_PORT", raising=False)
    env = tmp_path / ".env"
    env.write_text(HF_ENV + "PLACE_RESOLVE_PORT=geocode\n", encoding="utf-8")
    with pytest.raises(ConfigError, match="PLACE_RESOLVE_PORT"):
        Settings.load(env)
