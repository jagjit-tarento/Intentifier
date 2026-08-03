"""Batch screen Pilot tests (mocked run_batch — no network)."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from intentifier.batch import OVERALL_ID, BatchProbeResult, BatchResult, SummaryRow
from intentifier.classify import Prediction
from intentifier.config import Settings
from intentifier.runtime import RuntimeSession
from intentifier.tui.app import IntentifierApp
from intentifier.tui.screens.batch import BatchScreen
from intentifier.tui.screens.home import HomeScreen


def _settings(tmp_path: Path, sentences: str = "a\nb\n") -> Settings:
    env = tmp_path / ".env"
    env.write_text(
        "\n".join(
            [
                "EMBEDDER=hf",
                "EMBEDDING_MODEL=fake-mini",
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
    (tmp_path / "sentences.txt").write_text(sentences, encoding="utf-8")
    (tmp_path / "results").mkdir(parents=True, exist_ok=True)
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


async def test_home_opens_batch_with_b() -> None:
    app = IntentifierApp()
    async with app.run_test() as pilot:
        await pilot.pause()
        assert isinstance(pilot.app.screen, HomeScreen)
        await pilot.press("b")
        await pilot.pause()
        assert isinstance(pilot.app.screen, BatchScreen)
        assert pilot.app.screen.id == "batch-screen"


async def test_batch_run_mocked(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    settings = _settings(tmp_path, "alpha\nbeta\n")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        "intentifier.tui.screens.batch.Settings.load",
        lambda env_path=None: settings,
    )

    summary_path = tmp_path / "results" / "summary_test.tsv"
    summary_path.write_text("intent_id\tcount\tcorrect_count\taccuracy\n", encoding="utf-8")
    runs_path = tmp_path / "results" / "runs.tsv"

    pred = Prediction(
        capability_id="navigation",
        capability_distance=0.05,
        capability_top_k=[("navigation", 0.05)],
        intent_id="distance",
        distance=0.1,
        top_k=[("distance", 0.1)],
        embed_ms=0.0,
        classify_ms=0.0,
        total_ms=0.0,
    )
    fake_result = BatchResult(
        run_id="test",
        probes=(
            BatchProbeResult(text="alpha", prediction=pred, gold_intent="", correct=""),
            BatchProbeResult(text="beta", prediction=pred, gold_intent="", correct=""),
        ),
        summary_rows=(
            SummaryRow(intent_id="distance", count=2, correct_count=1, labeled_count=2),
            SummaryRow(intent_id=OVERALL_ID, count=2, correct_count=1, labeled_count=2),
        ),
        summary_path=summary_path,
        runs_path=runs_path,
    )

    def fake_run_batch(sentences, settings, **kwargs):
        assert kwargs.get("embedder") is None
        assert kwargs.get("bundle") is None
        on_progress = kwargs.get("on_progress")
        n = len(sentences)
        if on_progress is not None:
            for i, text in enumerate(sentences, start=1):
                on_progress(i, n, text)
        return fake_result

    monkeypatch.setattr("intentifier.tui.screens.batch.run_batch", fake_run_batch)
    monkeypatch.setattr("intentifier.tui.screens.batch.default_gold_path", lambda: None)

    app = IntentifierApp()
    async with app.run_test() as pilot:
        await pilot.pause()
        await pilot.press("b")
        await pilot.pause()
        screen = pilot.app.screen
        assert isinstance(screen, BatchScreen)
        await pilot.click("#btn-run")
        await pilot.app.workers.wait_for_complete()
        await pilot.pause()
        assert "Done" in str(screen.query_one("#batch-status").render())
        assert "2/2" in str(screen.query_one("#batch-progress").render())
        summary = str(screen.query_one("#batch-summary").render())
        assert OVERALL_ID in summary
        assert "overall_accuracy:" in summary
        assert "summary:" in str(screen.query_one("#batch-summary-path").render())


async def test_batch_run_passes_session_kwargs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    settings = _settings(tmp_path, "alpha\nbeta\n")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        "intentifier.tui.screens.batch.Settings.load",
        lambda env_path=None: settings,
    )
    session = _fake_session(settings)
    summary_path = tmp_path / "results" / "summary_test.tsv"
    summary_path.write_text("intent_id\tcount\tcorrect_count\taccuracy\n", encoding="utf-8")
    runs_path = tmp_path / "results" / "runs.tsv"
    pred = Prediction(
        capability_id="navigation",
        capability_distance=0.05,
        capability_top_k=[("navigation", 0.05)],
        intent_id="distance",
        distance=0.1,
        top_k=[("distance", 0.1)],
        embed_ms=0.0,
        classify_ms=0.0,
        total_ms=0.0,
    )
    fake_result = BatchResult(
        run_id="test",
        probes=(
            BatchProbeResult(text="alpha", prediction=pred, gold_intent="", correct=""),
            BatchProbeResult(text="beta", prediction=pred, gold_intent="", correct=""),
        ),
        summary_rows=(SummaryRow(intent_id=OVERALL_ID, count=2, correct_count=0, labeled_count=0),),
        summary_path=summary_path,
        runs_path=runs_path,
    )
    seen: dict[str, object] = {}

    def fake_run_batch(sentences, settings_arg, **kwargs):
        seen["settings"] = settings_arg
        seen["embedder"] = kwargs.get("embedder")
        seen["bundle"] = kwargs.get("bundle")
        seen["artifacts_dir"] = kwargs.get("artifacts_dir")
        seen["intents_path"] = kwargs.get("intents_path")
        seen["nlp"] = kwargs.get("nlp")
        return fake_result

    monkeypatch.setattr("intentifier.tui.screens.batch.run_batch", fake_run_batch)
    monkeypatch.setattr("intentifier.tui.screens.batch.default_gold_path", lambda: None)

    app = IntentifierApp(session=session)
    async with app.run_test() as pilot:
        await pilot.pause()
        await pilot.press("b")
        await pilot.pause()
        screen = pilot.app.screen
        assert isinstance(screen, BatchScreen)
        await pilot.click("#btn-run")
        await pilot.app.workers.wait_for_complete()
        await pilot.pause()
        assert "Done" in str(screen.query_one("#batch-status").render())

    assert seen["settings"] is session.settings
    assert seen["embedder"] is session.embedder
    assert seen["bundle"] is session.bundle
    assert seen["artifacts_dir"] == session.artifacts_dir
    assert seen["intents_path"] == session.intents_path
    assert seen["nlp"] is session.nlp


async def test_batch_empty_bank_error(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    settings = _settings(tmp_path, "# empty\n\n")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        "intentifier.tui.screens.batch.Settings.load",
        lambda env_path=None: settings,
    )
    monkeypatch.setattr("intentifier.tui.screens.batch.default_gold_path", lambda: None)

    app = IntentifierApp()
    async with app.run_test() as pilot:
        await pilot.pause()
        await pilot.press("b")
        await pilot.pause()
        screen = pilot.app.screen
        assert isinstance(screen, BatchScreen)
        await pilot.click("#btn-run")
        await pilot.app.workers.wait_for_complete()
        await pilot.pause()
        status = str(screen.query_one("#batch-status").render())
        assert "Error:" in status
        assert "empty" in status.lower()
