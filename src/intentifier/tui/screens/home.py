"""Home screen — Type / Select / Random / Batch."""

from __future__ import annotations

from textual import on
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Vertical
from textual.screen import Screen
from textual.widgets import Button, Footer, Header, Static

from intentifier.config import ConfigError, Settings
from intentifier.tui.screens.batch import BatchScreen
from intentifier.tui.screens.random import RandomScreen
from intentifier.tui.screens.select import SelectScreen
from intentifier.tui.screens.type import TypeScreen


class HomeScreen(Screen[None]):
    """Landing screen with Type / Select / Random / Batch entry."""

    BINDINGS = [
        Binding("t", "open_type", "Type", show=True),
        Binding("s", "open_select", "Select", show=True),
        Binding("r", "open_random", "Random", show=True),
        Binding("b", "open_batch", "Batch", show=True),
        Binding("q", "app.quit", "Quit", show=True),
    ]

    def compose(self) -> ComposeResult:
        yield Header()
        with Vertical(id="home"):
            yield Static("Intentifier", id="home-title")
            yield Static(
                "t Type · s Select · r Random · b Batch · q Quit",
                id="home-hint",
            )
            yield Static("", id="home-status")
            yield Button("Type probe", id="btn-type", variant="primary")
            yield Button("Select", id="btn-select")
            yield Button("Random", id="btn-random")
            yield Button("Batch", id="btn-batch")
        yield Footer()

    def on_mount(self) -> None:
        status = self.query_one("#home-status", Static)
        try:
            settings = Settings.load()
            status.update(f"embedder={settings.embedder} model={settings.embedding_model}")
        except ConfigError as exc:
            status.update(f"config: {exc}")

    def action_open_type(self) -> None:
        self.app.push_screen(TypeScreen(id="type-screen"))

    def action_open_select(self) -> None:
        self.app.push_screen(SelectScreen(id="select-screen"))

    def action_open_random(self) -> None:
        self.app.push_screen(RandomScreen(id="random-screen"))

    def action_open_batch(self) -> None:
        self.app.push_screen(BatchScreen(id="batch-screen"))

    @on(Button.Pressed, "#btn-type")
    def on_type_pressed(self) -> None:
        self.action_open_type()

    @on(Button.Pressed, "#btn-select")
    def on_select_pressed(self) -> None:
        self.action_open_select()

    @on(Button.Pressed, "#btn-random")
    def on_random_pressed(self) -> None:
        self.action_open_random()

    @on(Button.Pressed, "#btn-batch")
    def on_batch_pressed(self) -> None:
        self.action_open_batch()
