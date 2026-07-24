"""Textual app boot + Home preload UX (Pilot / headless — no network)."""

from __future__ import annotations

import threading
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from intentifier.config import Settings
from intentifier.runtime import RuntimeSession
from intentifier.tui.app import IntentifierApp, boot_tui
from intentifier.tui.screens.home import HomeScreen
from intentifier.tui.screens.type import TypeScreen


def _settings(tmp_path: Path) -> Settings:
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
    return Settings.load(env)


def _fake_session(settings: Settings) -> RuntimeSession:
    embedder = SimpleNamespace(name="hf", model_id=settings.embedding_model, dim=1)
    bundle = SimpleNamespace(
        capability_ids=[],
        capability_centroids=np.zeros((0, 1), dtype=np.float32),
        capability_example_counts=np.zeros((0,), dtype=np.int32),
        intent_ids=[],
        centroids=np.zeros((0, 1), dtype=np.float32),
        intent_capability_ids=[],
        example_counts=np.zeros((0,), dtype=np.int32),
        meta={},
    )
    return RuntimeSession(
        settings=settings,
        embedder=embedder,  # type: ignore[arg-type]
        bundle=bundle,  # type: ignore[arg-type]
        artifacts_dir=Path(settings.artifacts_dir),
        intents_path=Path(settings.intents_path),
    )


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
    settings = _settings(tmp_path)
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
        assert "preload off" in status


async def test_home_ready_with_injected_session(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    settings = _settings(tmp_path)
    monkeypatch.chdir(tmp_path)
    session = _fake_session(settings)
    app = IntentifierApp(session=session)
    async with app.run_test() as pilot:
        await pilot.pause()
        status = str(pilot.app.screen.query_one("#home-status").render())
        assert status.startswith("ready ·")
        assert "embedder=hf" in status
        assert "model=status-model" in status
        assert app.session_ready
        await pilot.press("t")
        await pilot.pause()
        assert isinstance(pilot.app.screen, TypeScreen)


async def test_home_preload_ready_mocked(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    settings = _settings(tmp_path)
    monkeypatch.chdir(tmp_path)
    session = _fake_session(settings)
    monkeypatch.setattr(
        "intentifier.tui.screens.home.load_runtime_session",
        lambda: session,
    )
    app = IntentifierApp(preload=True)
    async with app.run_test() as pilot:
        await pilot.pause()
        await pilot.app.workers.wait_for_complete()
        await pilot.pause()
        status = str(pilot.app.screen.query_one("#home-status").render())
        assert status.startswith("ready ·")
        assert app.session is session


async def test_home_preload_fail_mocked(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _settings(tmp_path)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        "intentifier.tui.screens.home.load_runtime_session",
        lambda: (_ for _ in ()).throw(ValueError("artifacts missing")),
    )
    app = IntentifierApp(preload=True)
    async with app.run_test() as pilot:
        await pilot.pause()
        await pilot.app.workers.wait_for_complete()
        await pilot.pause()
        status = str(pilot.app.screen.query_one("#home-status").render())
        assert status.startswith("load failed:")
        assert "artifacts missing" in status
        assert app.session is None
        assert app.session_error == "artifacts missing"
        await pilot.press("t")
        await pilot.pause()
        assert isinstance(pilot.app.screen, HomeScreen)


async def test_home_gate_refuses_while_loading(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    settings = _settings(tmp_path)
    monkeypatch.chdir(tmp_path)
    session = _fake_session(settings)
    release = threading.Event()

    def blocked_load() -> RuntimeSession:
        release.wait(timeout=5)
        return session

    monkeypatch.setattr(
        "intentifier.tui.screens.home.load_runtime_session",
        blocked_load,
    )
    app = IntentifierApp(preload=True)
    async with app.run_test() as pilot:
        await pilot.pause()
        status = str(pilot.app.screen.query_one("#home-status").render())
        assert "Loading" in status
        await pilot.press("t")
        await pilot.pause()
        assert isinstance(pilot.app.screen, HomeScreen)
        release.set()
        await pilot.app.workers.wait_for_complete()
        await pilot.pause()
        assert str(pilot.app.screen.query_one("#home-status").render()).startswith("ready ·")
        await pilot.press("t")
        await pilot.pause()
        assert isinstance(pilot.app.screen, TypeScreen)


def test_boot_tui_preload_passes_session(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    settings = _settings(tmp_path)
    object.__setattr__(settings, "tui_preload", True)
    session = _fake_session(settings)
    seen: dict[str, object] = {}

    monkeypatch.setattr(
        "intentifier.tui.app.load_runtime_session",
        lambda s=None: session,
    )

    class FakeApp:
        def __init__(self, *, preload: bool = False, session: RuntimeSession | None = None):
            seen["preload"] = preload
            seen["session"] = session

        def run(self) -> None:
            seen["ran"] = True

    monkeypatch.setattr("intentifier.tui.app.IntentifierApp", FakeApp)
    boot_tui(settings)
    assert seen["ran"] is True
    assert seen["session"] is session
    assert seen["preload"] is False


def test_boot_tui_preload_off_skips_load(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    settings = _settings(tmp_path)
    object.__setattr__(settings, "tui_preload", False)
    calls: list[object] = []

    def boom(_settings=None):
        calls.append(1)
        raise AssertionError("load_runtime_session should not run")

    monkeypatch.setattr("intentifier.tui.app.load_runtime_session", boom)

    class FakeApp:
        def __init__(self, *, preload: bool = False, session: RuntimeSession | None = None):
            assert session is None
            assert preload is False

        def run(self) -> None:
            calls.append("ran")

    monkeypatch.setattr("intentifier.tui.app.IntentifierApp", FakeApp)
    boot_tui(settings)
    assert calls == ["ran"]


def test_boot_tui_load_failure_exits(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    settings = _settings(tmp_path)
    object.__setattr__(settings, "tui_preload", True)

    monkeypatch.setattr(
        "intentifier.tui.app.load_runtime_session",
        lambda s=None: (_ for _ in ()).throw(ValueError("artifacts missing")),
    )

    class FakeApp:
        def __init__(self, **_kwargs):
            raise AssertionError("IntentifierApp should not start")

        def run(self) -> None:
            raise AssertionError("run should not be called")

    monkeypatch.setattr("intentifier.tui.app.IntentifierApp", FakeApp)
    with pytest.raises(SystemExit) as excinfo:
        boot_tui(settings)
    assert excinfo.value.code == 1
