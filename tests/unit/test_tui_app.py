"""Textual app boot (Pilot / headless — no network)."""

from __future__ import annotations

from intentifier.tui.app import IntentifierApp
from intentifier.tui.screens.home import HomeScreen


async def test_app_boots_home_screen() -> None:
    app = IntentifierApp()
    async with app.run_test() as pilot:
        await pilot.pause()
        assert isinstance(pilot.app.screen, HomeScreen)
        assert pilot.app.screen.id == "home-screen"
        assert pilot.app.screen.query_one("#home") is not None
        title = pilot.app.screen.query_one("#home-title")
        assert "Intentifier" in str(title.render())


async def test_quit_binding() -> None:
    app = IntentifierApp()
    async with app.run_test() as pilot:
        await pilot.pause()
        await pilot.press("q")
        await pilot.pause()
        assert pilot.app.return_code == 0
