"""ToolPort protocol (INIT-007 W4)."""

from __future__ import annotations

from typing import Protocol, runtime_checkable


@runtime_checkable
class ToolPort(Protocol):
    """Invokes a Cara-mapped action with filled args."""

    def invoke(self, cara_action: str, args: dict[str, str]) -> dict:
        """Return structured tool payload."""
        ...
