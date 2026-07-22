"""Verify Textual IntentifierApp boots headlessly (no HF)."""

from __future__ import annotations

import asyncio
import sys


def main() -> int:
    try:
        from intentifier.tui.app import IntentifierApp
        from intentifier.tui.screens.home import HomeScreen
    except ImportError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1

    async def _boot() -> None:
        app = IntentifierApp()
        async with app.run_test() as pilot:
            await pilot.pause()
            screen = pilot.app.screen
            if not isinstance(screen, HomeScreen):
                raise AssertionError(f"expected HomeScreen, got {type(screen)!r}")
            if screen.id != "home-screen":
                raise AssertionError(f"expected screen id home-screen, got {screen.id!r}")
            home = screen.query_one("#home")
            title = screen.query_one("#home-title")
            if home is None:
                raise AssertionError("missing #home")
            if "Intentifier" not in str(title.render()):
                raise AssertionError(f"unexpected title: {title.render()!r}")
            await pilot.press("q")
            await pilot.pause()
            if pilot.app.return_code != 0:
                raise AssertionError(f"expected return_code=0 got {pilot.app.return_code}")

    try:
        asyncio.run(_boot())
    except Exception as exc:  # noqa: BLE001 — verify script surfaces any failure
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1

    print("PASS verify_tui_app_boots screen=HomeScreen id=home-screen")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
