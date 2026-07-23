"""Intentifier Textual application."""

from __future__ import annotations

import sys

from textual.app import App
from textual.binding import Binding

from intentifier.config import ConfigError, Settings
from intentifier.runtime import RuntimeSession
from intentifier.tui.screens.home import HomeScreen


class IntentifierApp(App[None]):
    """Full-screen TUI entry (INIT-INTENTIFIER-002 / INIT-005).

    Production ``run()`` / ``__main__`` read ``TUI_PRELOAD`` from Settings.
    Pilot/unit tests default to ``preload=False`` to avoid HF I/O.
    """

    TITLE = "Intentifier"
    BINDINGS = [
        Binding("q", "quit", "Quit", show=True),
        Binding("ctrl+c", "quit", "Quit", show=False),
    ]

    def __init__(
        self,
        *,
        preload: bool = False,
        session: RuntimeSession | None = None,
    ) -> None:
        super().__init__()
        self.preload = preload and session is None
        self.session = session
        self.session_error: str | None = None

    @property
    def session_ready(self) -> bool:
        return self.session is not None

    async def on_mount(self) -> None:
        await self.push_screen(HomeScreen(id="home-screen"))


def run() -> None:
    """Run the Intentifier TUI (blocking); preload from ``TUI_PRELOAD`` in Settings."""
    try:
        settings = Settings.load()
    except ConfigError as exc:
        print(f"Config error: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
    IntentifierApp(preload=settings.tui_preload).run()
