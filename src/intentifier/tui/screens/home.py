"""Home screen — navigate to Type (W2); select/random/batch later."""

from __future__ import annotations

from textual import on
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Vertical
from textual.screen import Screen
from textual.widgets import Button, Footer, Header, Static

from intentifier.tui.screens.type import TypeScreen


class HomeScreen(Screen[None]):
    """Landing screen with Type probe entry."""

    BINDINGS = [
        Binding("t", "open_type", "Type", show=True),
        Binding("q", "app.quit", "Quit", show=True),
    ]

    def compose(self) -> ComposeResult:
        yield Header()
        with Vertical(id="home"):
            yield Static("Intentifier", id="home-title")
            yield Static(
                "Press t or Type probe to classify. Press q to quit.",
                id="home-hint",
            )
            yield Button("Type probe", id="btn-type", variant="primary")
        yield Footer()

    def action_open_type(self) -> None:
        self.app.push_screen(TypeScreen(id="type-screen"))

    @on(Button.Pressed, "#btn-type")
    def on_type_pressed(self) -> None:
        self.action_open_type()
