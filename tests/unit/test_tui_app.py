"""Textual app boot (Pilot / headless — no network)."""

from __future__ import annotations

from pathlib import Path

import pytest

from intentifier.config import Settings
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
        assert pilot.app.screen.query_one("#home-status") is not None


async def test_quit_binding() -> None:
    app = IntentifierApp()
    async with app.run_test() as pilot:
        await pilot.pause()
        await pilot.press("q")
        await pilot.pause()
        assert pilot.app.return_code == 0


async def test_home_status_from_settings(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    env = tmp_path / ".env"
    env.write_text(
        "\n".join(
            [
                "EMBEDDER=hf",
                "EMBEDDING_MODEL=status-model",
                "COMPARISON_METHOD=cosine_distance",
                "OPENAI_BASE_URL=https://api.openai.com/v1",
                "OPENAI_API_KEY=",
                f"INTENTS_PATH={tmp_path / 'intents.yaml'}",
                f"SENTENCES_PATH={tmp_path / 'sentences.txt'}",
                f"ARTIFACTS_DIR={tmp_path / 'artifacts'}",
                f"RESULTS_DIR={tmp_path / 'results'}",
                "VERIFY_HF=0",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    (tmp_path / "intents.yaml").write_text("version: 1\nintents: {}\n", encoding="utf-8")
    (tmp_path / "sentences.txt").write_text("hi\n", encoding="utf-8")
    settings = Settings.load(env)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        "intentifier.tui.screens.home.Settings.load",
        lambda env_path=None: settings,
    )

    app = IntentifierApp()
    async with app.run_test() as pilot:
        await pilot.pause()
        status = str(pilot.app.screen.query_one("#home-status").render())
        assert "embedder=hf" in status
        assert "model=status-model" in status
