"""ToolPort factory from Settings."""

from __future__ import annotations

from intentifier.config import Settings
from intentifier.tools.base import ToolPort
from intentifier.tools.fake import FakeToolPort


def build_tool_port(settings: Settings) -> ToolPort:
    if settings.tool_port == "fake":
        return FakeToolPort()
    raise ValueError(f"Unsupported TOOL_PORT: {settings.tool_port!r}")
