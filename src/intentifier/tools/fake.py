"""In-repo FakeToolPort for Done (INIT-007 W4)."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class FakeToolPort:
    """Records invokes; returns deterministic payload for units."""

    calls: list[tuple[str, dict[str, str]]] = field(default_factory=list)

    def invoke(self, cara_action: str, args: dict[str, str]) -> dict:
        copied = dict(args)
        self.calls.append((cara_action, copied))
        return {
            "ok": True,
            "cara_action": cara_action,
            "args": copied,
        }

    @property
    def call_count(self) -> int:
        return len(self.calls)
