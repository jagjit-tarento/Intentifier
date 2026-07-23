"""Shared helpers for live verify scripts (INIT-INTENTIFIER-005 W4)."""

from __future__ import annotations

from pathlib import Path

from intentifier.artifacts import load_artifacts
from intentifier.config import Settings
from intentifier.embedders.base import Embedder
from intentifier.runtime import RuntimeSession


def session_from_precompute(
    *,
    env_path: Path,
    embedder: Embedder,
    artifacts_dir: Path,
    intents_path: Path,
) -> RuntimeSession:
    """Build a warm RuntimeSession reusing the verify precompute embedder.

    Call after env overrides (ARTIFACTS_DIR, …) are set so Settings picks them up.
    """
    settings = Settings.load(env_path)
    bundle = load_artifacts(artifacts_dir)
    return RuntimeSession(
        settings=settings,
        embedder=embedder,
        bundle=bundle,
        artifacts_dir=Path(artifacts_dir),
        intents_path=Path(intents_path),
    )


def assert_home_session_ready(app) -> None:
    """Assert Home shows ready status for an injected session."""
    if not getattr(app, "session_ready", False):
        raise AssertionError("expected app.session_ready after inject")
    status = str(app.screen.query_one("#home-status").render())
    if not status.startswith("ready ·"):
        raise AssertionError(f"expected ready Home status, got {status!r}")
