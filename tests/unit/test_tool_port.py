"""Unit tests for FakeToolPort (INIT-007 W4)."""

from __future__ import annotations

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
