"""Home screen — Type / Select / Random / Batch."""

from __future__ import annotations

from textual import on, work
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Vertical
from textual.screen import Screen
from textual.widgets import Button, Footer, Header, Static

from intentifier.config import ConfigError, Settings
from intentifier.runtime import RuntimeSession, load_runtime_session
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
        from intentifier.tui.app import IntentifierApp

        app = self.app
        assert isinstance(app, IntentifierApp)
        status = self.query_one("#home-status", Static)
        if app.session is not None:
            self._show_ready(app.session)
            return
        if not app.preload:
            try:
                settings = Settings.load()
                status.update(
                    f"embedder={settings.embedder} model={settings.embedding_model} (preload off)"
                )
            except ConfigError as exc:
                status.update(f"config: {exc}")
            return
        status.update("Loading embedder + artifacts…")
        self._preload_worker()

    @work(thread=True, exclusive=True)
    def _preload_worker(self) -> None:
        try:
            session = load_runtime_session()
        except (ConfigError, OSError, ValueError) as exc:
            self.app.call_from_thread(self._show_preload_error, str(exc))
            return
        self.app.call_from_thread(self._show_ready, session)

    def _show_ready(self, session: RuntimeSession) -> None:
        from intentifier.tui.app import IntentifierApp

        app = self.app
        assert isinstance(app, IntentifierApp)
        app.session = session
        app.session_error = None
        self.query_one("#home-status", Static).update(
            f"ready · embedder={session.settings.embedder} model={session.settings.embedding_model}"
        )

    def _show_preload_error(self, message: str) -> None:
        from intentifier.tui.app import IntentifierApp

        app = self.app
        assert isinstance(app, IntentifierApp)
        app.session = None
        app.session_error = message
        self.query_one("#home-status", Static).update(f"load failed: {message}")
        self.notify(message, severity="error")

    def _ensure_ready_or_notify(self) -> bool:
        from intentifier.tui.app import IntentifierApp

        app = self.app
        assert isinstance(app, IntentifierApp)
        if app.session is not None or not app.preload:
            return True
        if app.session_error:
            self.notify(f"Startup load failed: {app.session_error}", severity="error")
            return False
        self.notify("Still loading embedder + artifacts…", severity="warning")
        return False

    def action_open_type(self) -> None:
        if not self._ensure_ready_or_notify():
            return
        self.app.push_screen(TypeScreen(id="type-screen"))

    def action_open_select(self) -> None:
        if not self._ensure_ready_or_notify():
            return
        self.app.push_screen(SelectScreen(id="select-screen"))

    def action_open_random(self) -> None:
        if not self._ensure_ready_or_notify():
            return
        self.app.push_screen(RandomScreen(id="random-screen"))

    def action_open_batch(self) -> None:
        if not self._ensure_ready_or_notify():
            return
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
