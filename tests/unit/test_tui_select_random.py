"""Select / Random screen Pilot tests (mocked classify_and_log — no network)."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from intentifier.args import ArgsResult
from intentifier.classify import Prediction
from intentifier.config import Settings
from intentifier.logging_tsv import append_run
from intentifier.route import RouteDecision
from intentifier.runtime import RuntimeSession
from intentifier.tui.app import IntentifierApp
from intentifier.tui.screens.home import HomeScreen
from intentifier.tui.screens.random import RandomScreen
from intentifier.tui.screens.select import SelectScreen

SLICE_ARGS = ArgsResult(
    intent_id="distance",
    cara_action="navigation.distance",
    args={"destination": "Mysore"},
    missing_required=(),
)


def _decision(prediction: Prediction, args_result: ArgsResult = SLICE_ARGS) -> RouteDecision:
    return RouteDecision(
        prediction=prediction,
        args_result=args_result,
        extract_confidence=0.9,
        route="direct",
        tool_result={"ok": True},
        response_text='Invoked navigation.distance with {"destination":"Mysore"}',
        llm_used=False,
    )


def _settings(tmp_path: Path, sentences: str) -> Settings:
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


def _fake_classify(prediction: Prediction, expected_mode: str):
    def fake(text, input_mode, settings, **kwargs):
        assert input_mode == expected_mode
        append_run(
            settings.results_dir,
            embedder=settings.embedder,
            embedding_model=settings.embedding_model,
            comparison_method=settings.comparison_method,
            input_mode=input_mode,
            input_text=text,
            predicted_capability=prediction.capability_id,
            capability_distance=prediction.capability_distance,
            top3_capabilities=list(prediction.capability_top_k),
            predicted_intent=prediction.intent_id,
            distance=prediction.distance,
            top3_intents=list(prediction.top_k),
            embed_ms=prediction.embed_ms,
            classify_ms=prediction.classify_ms,
            total_ms=prediction.total_ms,
            args_json='{"destination":"Mysore"}',
            missing_required="",
            extract_confidence="0.9",
            route="direct",
            tool_action="navigation.distance",
            llm_used="false",
            response_text='Invoked navigation.distance with {"destination":"Mysore"}',
        )
        return _decision(prediction, SLICE_ARGS)

    return fake


PREDICTION = Prediction(
    capability_id="navigation",
    capability_distance=0.04,
    capability_top_k=[("navigation", 0.04), ("media", 0.5)],
    intent_id="distance",
    distance=0.05,
    top_k=[("distance", 0.05)],
    embed_ms=12.3,
    classify_ms=0.045,
    total_ms=12.345,
)


async def test_home_opens_select_and_random() -> None:
    app = IntentifierApp()
    async with app.run_test() as pilot:
        await pilot.pause()
        assert isinstance(pilot.app.screen, HomeScreen)
        await pilot.press("s")
        await pilot.pause()
        assert isinstance(pilot.app.screen, SelectScreen)
        assert pilot.app.screen.id == "select-screen"
        await pilot.press("escape")
        await pilot.pause()
        await pilot.press("r")
        await pilot.pause()
        assert isinstance(pilot.app.screen, RandomScreen)
        assert pilot.app.screen.id == "random-screen"


async def test_select_classify_mocked(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    settings = _settings(
        tmp_path,
        "How far is Mysore from here?\nPlay a song\nWhat time is it?\n",
    )
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        "intentifier.tui.screens.select.Settings.load",
        lambda env_path=None: settings,
    )
    monkeypatch.setattr(
        "intentifier.tui.screens.select.classify_and_log",
        _fake_classify(PREDICTION, "select"),
    )

    app = IntentifierApp()
    async with app.run_test() as pilot:
        await pilot.pause()
        await pilot.press("s")
        await pilot.pause()
        screen = pilot.app.screen
        assert isinstance(screen, SelectScreen)
        option_list = screen.query_one("#sentence-list")
        assert option_list.option_count == 3
        option_list.highlighted = 0
        await pilot.click("#btn-classify")
        await pilot.app.workers.wait_for_complete()
        await pilot.pause()
        assert "Done" in str(screen.query_one("#select-status").render())
        assert "navigation" in str(screen.query_one("#result-capability").render())
        assert "distance" in str(screen.query_one("#result-intent").render())
        assert "embed_ms: 12.3 ms" in str(screen.query_one("#result-embed-ms").render())
        assert "classify_ms: 0.045 ms" in str(screen.query_one("#result-classify-ms").render())
        assert "args: destination=Mysore" in str(screen.query_one("#result-args").render())
        assert "missing_required: (none)" in str(screen.query_one("#result-missing").render())
        assert "extract_confidence: 0.9" in str(screen.query_one("#result-confidence").render())
        assert "route: direct" in str(screen.query_one("#result-route").render())
        assert "outcome: tool" in str(screen.query_one("#result-outcome").render())
        assert "response: Invoked navigation.distance" in str(
            screen.query_one("#result-response").render()
        )
        assert screen.query_one("#select-results") is not None
        rows = (tmp_path / "results" / "runs.tsv").read_text(encoding="utf-8").splitlines()
        assert len(rows) == 2
        assert "\tselect\t" in rows[1]
        assert "predicted_capability" in rows[0]
        assert "How far is Mysore from here?" in rows[1]


async def test_select_classify_passes_session_kwargs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    settings = _settings(tmp_path, "alpha\nbeta\n")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        "intentifier.tui.screens.select.Settings.load",
        lambda env_path=None: settings,
    )
    session = _fake_session(settings)
    seen: dict[str, object] = {}

    def fake(text, input_mode, settings_arg, **kwargs):
        seen["embedder"] = kwargs.get("embedder")
        seen["bundle"] = kwargs.get("bundle")
        seen["nlp"] = kwargs.get("nlp")
        return _decision(PREDICTION)

    monkeypatch.setattr("intentifier.tui.screens.select.classify_and_log", fake)

    app = IntentifierApp(session=session)
    async with app.run_test() as pilot:
        await pilot.pause()
        await pilot.press("s")
        await pilot.pause()
        screen = pilot.app.screen
        assert isinstance(screen, SelectScreen)
        screen.query_one("#sentence-list").highlighted = 0
        await pilot.click("#btn-classify")
        await pilot.app.workers.wait_for_complete()
        await pilot.pause()
        assert "Done" in str(screen.query_one("#select-status").render())

    assert seen["embedder"] is session.embedder
    assert seen["bundle"] is session.bundle
    assert seen["nlp"] is session.nlp


async def test_random_classify_mocked(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    settings = _settings(
        tmp_path,
        "How far is Mysore from here?\nPlay a song\nWhat time is it?\n",
    )
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        "intentifier.tui.screens.random.Settings.load",
        lambda env_path=None: settings,
    )
    monkeypatch.setattr(
        "intentifier.tui.screens.random.classify_and_log",
        _fake_classify(PREDICTION, "random"),
    )

    app = IntentifierApp()
    async with app.run_test() as pilot:
        await pilot.pause()
        await pilot.press("r")
        await pilot.pause()
        screen = pilot.app.screen
        assert isinstance(screen, RandomScreen)
        screen.query_one("#seed-input").value = "42"
        await pilot.click("#btn-classify")
        await pilot.app.workers.wait_for_complete()
        await pilot.pause()
        assert "Done" in str(screen.query_one("#random-status").render())
        assert "picked:" in str(screen.query_one("#picked-probe").render())
        assert "navigation" in str(screen.query_one("#result-capability").render())
        assert "embed_ms: 12.3 ms" in str(screen.query_one("#result-embed-ms").render())
        assert "classify_ms: 0.045 ms" in str(screen.query_one("#result-classify-ms").render())
        assert "args: destination=Mysore" in str(screen.query_one("#result-args").render())
        assert "missing_required: (none)" in str(screen.query_one("#result-missing").render())
        assert "route: direct" in str(screen.query_one("#result-route").render())
        assert "outcome: tool" in str(screen.query_one("#result-outcome").render())
        rows = (tmp_path / "results" / "runs.tsv").read_text(encoding="utf-8").splitlines()
        assert len(rows) == 2
        assert "\trandom\t" in rows[1]
        assert "predicted_capability" in rows[0]


async def test_random_classify_passes_session_kwargs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    settings = _settings(tmp_path, "alpha\nbeta\n")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        "intentifier.tui.screens.random.Settings.load",
        lambda env_path=None: settings,
    )
    session = _fake_session(settings)
    seen: dict[str, object] = {}

    def fake(text, input_mode, settings_arg, **kwargs):
        seen["embedder"] = kwargs.get("embedder")
        seen["bundle"] = kwargs.get("bundle")
        seen["nlp"] = kwargs.get("nlp")
        return _decision(PREDICTION)

    monkeypatch.setattr("intentifier.tui.screens.random.classify_and_log", fake)

    app = IntentifierApp(session=session)
    async with app.run_test() as pilot:
        await pilot.pause()
        await pilot.press("r")
        await pilot.pause()
        screen = pilot.app.screen
        assert isinstance(screen, RandomScreen)
        screen.query_one("#seed-input").value = "7"
        await pilot.click("#btn-classify")
        await pilot.app.workers.wait_for_complete()
        await pilot.pause()
        assert "Done" in str(screen.query_one("#random-status").render())

    assert seen["embedder"] is session.embedder
    assert seen["bundle"] is session.bundle
    assert seen["nlp"] is session.nlp


async def test_random_bad_seed(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    settings = _settings(tmp_path, "alpha\nbeta\n")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        "intentifier.tui.screens.random.Settings.load",
        lambda env_path=None: settings,
    )

    app = IntentifierApp()
    async with app.run_test() as pilot:
        await pilot.pause()
        await pilot.press("r")
        await pilot.pause()
        screen = pilot.app.screen
        assert isinstance(screen, RandomScreen)
        screen.query_one("#seed-input").value = "not-an-int"
        await pilot.click("#btn-classify")
        await pilot.pause()
        status = str(screen.query_one("#random-status").render())
        assert "Error:" in status
        assert "integer" in status
