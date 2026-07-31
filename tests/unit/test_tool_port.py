"""Unit tests for FakeToolPort (INIT-007 W4; INIT-010 W3 structured keys)."""

from __future__ import annotations

from intentifier.args.extract import extract_args
from intentifier.args.types import ArgsResult
from intentifier.route import ROUTE_DIRECT, ROUTE_LLM
from intentifier.tools import FakeToolPort, invoke_for_route


def test_fake_tool_port_records_and_returns_payload() -> None:
    port = FakeToolPort()
    result = port.invoke("navigation.distance", {"destination": "Mysore"})
    assert port.call_count == 1
    assert port.calls[0] == ("navigation.distance", {"destination": "Mysore"})
    assert result == {
        "ok": True,
        "cara_action": "navigation.distance",
        "args": {"destination": "Mysore"},
    }


def test_fake_tool_port_music_play_structured_keys() -> None:
    args = extract_args("Play Believer by Imagine Dragons on Spotify", "music_play")
    assert args.missing_required == ()
    assert args.args["track"] == "Believer"
    port = FakeToolPort()
    port.invoke(args.cara_action, dict(args.args))
    assert port.calls[0][0] == "media.play"
    recorded = port.calls[0][1]
    assert recorded["track"] == "Believer"
    assert recorded["artist"] == "Imagine Dragons"
    assert recorded["platform"] == "spotify"
    assert "query" not in recorded


def test_fake_tool_port_make_call_contact_key() -> None:
    args = extract_args("Call 9876543210", "make_call")
    port = FakeToolPort()
    port.invoke(args.cara_action, dict(args.args))
    assert port.calls[0] == ("communication.call", {"contact": "9876543210"})


def test_invoke_for_route_direct_only() -> None:
    port = FakeToolPort()
    args = ArgsResult(
        intent_id="distance",
        cara_action="navigation.distance",
        args={"destination": "Mysore"},
        missing_required=(),
    )
    result, action = invoke_for_route(ROUTE_DIRECT, args, port)
    assert action == "navigation.distance"
    assert result is not None
    assert port.call_count == 1

    result2, action2 = invoke_for_route(ROUTE_LLM, args, port)
    assert result2 is None
    assert action2 == ""
    assert port.call_count == 1
