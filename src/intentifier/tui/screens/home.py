"""Home screen placeholder (W1)."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Vertical
from textual.screen import Screen
from textual.widgets import Footer, Header, Static


class HomeScreen(Screen[None]):
    """Landing screen — type/select/random/batch arrive in later waves."""

    BINDINGS = [
        Binding("q", "app.quit", "Quit", show=True),
    ]

    def compose(self) -> ComposeResult:
        yield Header()
        with Vertical(id="home"):
            yield Static("Intentifier", id="home-title")
            yield Static(
                "TUI scaffold (W1). Type / select / random / batch screens come next.\n"
                "Press q to quit.",
                id="home-hint",
            )
        yield Footer()
