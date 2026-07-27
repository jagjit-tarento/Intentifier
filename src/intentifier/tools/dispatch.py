"""Dispatch ToolPort when route is direct (INIT-007 W4)."""

from __future__ import annotations

from intentifier.args.types import ArgsResult
from intentifier.route import ROUTE_DIRECT
from intentifier.tools.base import ToolPort


def invoke_for_route(
    route: str,
    args_result: ArgsResult,
    tool_port: ToolPort,
) -> tuple[dict | None, str]:
    """Invoke tool only for ``direct``; return ``(tool_result, tool_action)``."""
    if route != ROUTE_DIRECT:
        return None, ""
    result = tool_port.invoke(args_result.cara_action, dict(args_result.args))
    return result, args_result.cara_action
