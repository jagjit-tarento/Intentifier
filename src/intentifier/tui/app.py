"""Intentifier Textual application."""

from __future__ import annotations

from textual.app import App
from textual.binding import Binding

from intentifier.tui.screens.home import HomeScreen


class IntentifierApp(App[None]):
    """Full-screen TUI entry (INIT-INTENTIFIER-002)."""

    TITLE = "Intentifier"
    BINDINGS = [
        Binding("q", "quit", "Quit", show=True),
        Binding("ctrl+c", "quit", "Quit", show=False),
    ]

    async def on_mount(self) -> None:
        await self.push_screen(HomeScreen(id="home-screen"))


def run() -> None:
    """Run the Intentifier TUI (blocking)."""
    IntentifierApp().run()
