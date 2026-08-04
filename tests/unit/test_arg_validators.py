"""Enum arg validators (INIT-010 W4)."""

from __future__ import annotations

from intentifier.args.extract import _finalize_filled
from intentifier.args.schema import ArgDef, IntentArgSchema
from intentifier.args.validate import apply_enum_validators


def test_apply_enum_validators_clears_unknown() -> None:
    schema = IntentArgSchema(
        intent_id="distance",
        cara_action="navigation.distance",
        args={
            "destination": ArgDef(name="destination", type="place", required=True),
            "mode": ArgDef(
                name="mode",
                type="enum",
                required=False,
                values=("drive", "walk", "cycle", "transit"),
            ),
        },
    )
    filled, cleared = apply_enum_validators(
        {"destination": "Mysore", "mode": "fly"},
        schema,
    )
    assert filled == {"destination": "Mysore"}
    assert cleared == frozenset({"mode"})


def test_apply_enum_validators_normalizes_case() -> None:
    schema = IntentArgSchema(
        intent_id="distance",
        cara_action="navigation.distance",
        args={
            "mode": ArgDef(
                name="mode",
                type="enum",
                required=False,
                values=("drive", "walk"),
            ),
        },
    )
    filled, cleared = apply_enum_validators({"mode": "WALK"}, schema)
    assert filled == {"mode": "walk"}
    assert cleared == frozenset()


def test_finalize_clears_bad_enum_and_keeps_required() -> None:
    schema = IntentArgSchema(
        intent_id="distance",
        cara_action="navigation.distance",
        args={
            "destination": ArgDef(name="destination", type="place", required=True),
            "mode": ArgDef(
                name="mode",
                type="enum",
                required=False,
                values=("drive", "walk", "cycle", "transit"),
            ),
        },
    )
    filled, missing, strength, place_candidates = _finalize_filled(
        {"destination": "Mysore", "mode": "hover"},
        schema,
        strong_rule=True,
    )
    assert filled == {"destination": "Mysore"}
    assert missing == ()
    assert strength == 0.9
    assert place_candidates == ()
