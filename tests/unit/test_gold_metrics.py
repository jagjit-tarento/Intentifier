"""Unit tests for extract gold metrics (INIT-010 W1)."""

from __future__ import annotations

from intentifier.args.gold_metrics import is_exact, is_false_complete
from intentifier.args.types import ArgsResult


def _result(args: dict[str, str], missing: tuple[str, ...] = ()) -> ArgsResult:
    return ArgsResult(
        intent_id="navigate_direct",
        cara_action="navigation.navigate",
        args=args,
        missing_required=missing,
    )


def test_is_exact_match() -> None:
    assert is_exact(_result({"destination": "Marina Beach"}), {"destination": "Marina Beach"}, ())


def test_is_exact_missing_mismatch() -> None:
    assert not is_exact(_result({}), {"destination": "x"}, ())
    assert is_exact(_result({}, ("destination",)), {}, ("destination",))


def test_false_complete_wrong_value() -> None:
    assert is_false_complete(
        _result({"destination": "Wrong Place"}),
        {"destination": "Marina Beach"},
        (),
    )


def test_false_complete_not_when_missing() -> None:
    assert not is_false_complete(
        _result({}, ("destination",)),
        {"destination": "Marina Beach"},
        (),
    )


def test_false_complete_not_when_gold_incomplete() -> None:
    assert not is_false_complete(
        _result({"destination": "x"}),
        {},
        ("destination",),
    )


def test_false_complete_not_when_gold_empty_complete() -> None:
    # zero-arg style gold
    assert not is_false_complete(_result({}), {}, ())


def test_false_complete_not_when_exact() -> None:
    assert not is_false_complete(
        _result({"destination": "Marina Beach"}),
        {"destination": "Marina Beach"},
        (),
    )
