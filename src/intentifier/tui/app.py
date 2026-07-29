"""Intentifier Textual application."""

from __future__ import annotations

import sys

from textual.app import App
from textual.binding import Binding

from intentifier.config import ConfigError, Settings
from intentifier.runtime import RuntimeSession, load_runtime_session
from intentifier.tui.screens.home import HomeScreen


class IntentifierApp(App[None]):
    """Full-screen TUI entry (INIT-INTENTIFIER-002 / INIT-005).

    Production ``boot_tui`` / ``__main__`` warm-load the session *before*
    ``App.run`` when ``TUI_PRELOAD=1`` (avoids macOS Textual+HF ``fds_to_keep``).
    Pilot/unit tests default to ``preload=False`` to avoid HF I/O.
    """

    TITLE = "Intentifier"
    # INIT-008 W6: cap Select OptionList; scroll Type/Select result panes.
    CSS = """
    #sentence-list {
        height: 12;
        max-height: 40%;
    }
    #select-results,
    #type-results {
        height: 1fr;
    }
    """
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


def boot_tui(settings: Settings) -> None:
    """Load warm session (if configured) then run the TUI.

    HF / sentence-transformers init must happen outside Textual so macOS does
    not hit ``ValueError: bad value(s) in fds_to_keep`` from hub/tqdm spawn.
    """
    session: RuntimeSession | None = None
    if settings.tui_preload:
        print("Loading embedder + artifacts…", file=sys.stderr)
        try:
            session = load_runtime_session(settings)
        except (ConfigError, OSError, ValueError) as exc:
            print(f"Startup load failed: {exc}", file=sys.stderr)
            raise SystemExit(1) from exc
        IntentifierApp(session=session).run()
        return
    IntentifierApp().run()


def run() -> None:
    """Run the Intentifier TUI (blocking); preload from ``TUI_PRELOAD`` in Settings."""
    try:
        settings = Settings.load()
    except ConfigError as exc:
        print(f"Config error: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
    boot_tui(settings)
