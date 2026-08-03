"""Type screen Pilot tests (mocked classify_and_log — no network)."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from intentifier.args import ArgsResult
from intentifier.classify import ClassifyError, Prediction
from intentifier.config import Settings
from intentifier.route import RouteDecision
from intentifier.runtime import RuntimeSession
from intentifier.tui.app import IntentifierApp
from intentifier.tui.screens.home import HomeScreen
from intentifier.tui.screens.type import TypeScreen

SLICE_ARGS = ArgsResult(
    intent_id="distance",
    cara_action="navigation.distance",
    args={"destination": "Mysore"},
    missing_required=(),
)

EMPTY_ARGS = ArgsResult(
    intent_id="music_play",
    cara_action="",
    args={},
    missing_required=(),
)


_UNSET = object()


def _decision(
    prediction: Prediction,
    args_result: ArgsResult,
    *,
    route: str = "direct",
    extract_confidence: float = 0.9,
    response_text: str = 'Invoked navigation.distance with {"destination":"Mysore"}',
    llm_used: bool = False,
    tool_result: dict | None | object = _UNSET,
) -> RouteDecision:
    resolved: dict | None = {"ok": True} if tool_result is _UNSET else tool_result  # type: ignore[assignment]
    return RouteDecision(
        prediction=prediction,
        args_result=args_result,
        extract_confidence=extract_confidence,
        route=route,
        tool_result=resolved,
        response_text=response_text,
        llm_used=llm_used,
    )


def _settings(tmp_path: Path) -> Settings:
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
    (tmp_path / "sentences.txt").write_text("hello\n", encoding="utf-8")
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


async def test_home_opens_type_with_t() -> None:
    app = IntentifierApp()
    async with app.run_test() as pilot:
        await pilot.pause()
        assert isinstance(pilot.app.screen, HomeScreen)
        await pilot.press("t")
        await pilot.pause()
        assert isinstance(pilot.app.screen, TypeScreen)
        assert pilot.app.screen.id == "type-screen"


async def test_type_classify_mocked(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    settings = _settings(tmp_path)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        "intentifier.tui.screens.type.Settings.load",
        lambda env_path=None: settings,
    )

    prediction = Prediction(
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

    def fake_classify_and_log(text, input_mode, settings, **kwargs):
        assert input_mode == "type"
        assert kwargs.get("embedder") is None
        assert kwargs.get("bundle") is None
        from intentifier.logging_tsv import append_run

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

    monkeypatch.setattr(
        "intentifier.tui.screens.type.classify_and_log",
        fake_classify_and_log,
    )

    app = IntentifierApp()
    async with app.run_test() as pilot:
        await pilot.pause()
        await pilot.press("t")
        await pilot.pause()
        screen = pilot.app.screen
        assert isinstance(screen, TypeScreen)

        probe = screen.query_one("#probe-input")
        probe.value = "How far is Mysore from here?"
        await pilot.click("#btn-classify")
        await pilot.app.workers.wait_for_complete()
        await pilot.pause()

        assert "navigation" in str(screen.query_one("#result-capability").render())
        assert "0.040000" in str(screen.query_one("#result-capability-distance").render())
        assert "distance" in str(screen.query_one("#result-intent").render())
        assert "0.050000" in str(screen.query_one("#result-distance").render())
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
        assert "distance:0.050000" in str(screen.query_one("#result-top3").render())
        assert "Done" in str(screen.query_one("#type-status").render())

        rows = (tmp_path / "results" / "runs.tsv").read_text(encoding="utf-8").splitlines()
        assert len(rows) == 2
        assert "\ttype\t" in rows[1]
        assert "predicted_capability" in rows[0]
        assert "\tnavigation\t" in rows[1]


async def test_type_classify_shows_empty_args(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    settings = _settings(tmp_path)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        "intentifier.tui.screens.type.Settings.load",
        lambda env_path=None: settings,
    )
    prediction = Prediction(
        capability_id="media",
        capability_distance=0.1,
        capability_top_k=[("media", 0.1)],
        intent_id="music_play",
        distance=0.2,
        top_k=[("music_play", 0.2)],
        embed_ms=1.0,
        classify_ms=0.1,
        total_ms=1.1,
    )

    def fake_classify_and_log(text, input_mode, settings, **kwargs):
        return _decision(
            prediction,
            EMPTY_ARGS,
            route="ask",
            extract_confidence=0.4,
            response_text="Missing required: query",
            llm_used=True,
            tool_result=None,
        )

    monkeypatch.setattr(
        "intentifier.tui.screens.type.classify_and_log",
        fake_classify_and_log,
    )

    app = IntentifierApp()
    async with app.run_test() as pilot:
        await pilot.pause()
        await pilot.press("t")
        await pilot.pause()
        screen = pilot.app.screen
        assert isinstance(screen, TypeScreen)
        screen.query_one("#probe-input").value = "Play a song"
        await pilot.click("#btn-classify")
        await pilot.app.workers.wait_for_complete()
        await pilot.pause()
        assert "args: (none)" in str(screen.query_one("#result-args").render())
        assert "missing_required: (none)" in str(screen.query_one("#result-missing").render())
        assert "route: ask" in str(screen.query_one("#result-route").render())
        assert "outcome: ask" in str(screen.query_one("#result-outcome").render())
        assert "Awaiting follow-up" in str(screen.query_one("#type-status").render())
        assert screen._ask_pending is not None


async def test_type_ask_merge_followup(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    settings = _settings(tmp_path)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        "intentifier.tui.screens.type.Settings.load",
        lambda env_path=None: settings,
    )
    prediction = Prediction(
        capability_id="communication",
        capability_distance=0.05,
        capability_top_k=[("communication", 0.05)],
        intent_id="make_call",
        distance=0.05,
        top_k=[("make_call", 0.05)],
        embed_ms=1.0,
        classify_ms=0.1,
        total_ms=1.1,
    )
    incomplete = ArgsResult(
        intent_id="make_call",
        cara_action="communication.call",
        args={},
        missing_required=("contact",),
        rule_strength=0.5,
    )
    complete = ArgsResult(
        intent_id="make_call",
        cara_action="communication.call",
        args={"contact": "Mom"},
        missing_required=(),
        rule_strength=0.9,
    )

    def fake_classify_and_log(text, input_mode, settings_arg, **kwargs):
        from intentifier.logging_tsv import append_run

        append_run(
            settings_arg.results_dir,
            embedder=settings_arg.embedder,
            embedding_model=settings_arg.embedding_model,
            comparison_method=settings_arg.comparison_method,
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
            args_json="{}",
            missing_required="contact",
            extract_confidence="0.4",
            route="ask",
            tool_action="",
            llm_used="true",
            response_text="Missing required: contact",
        )
        return _decision(
            prediction,
            incomplete,
            route="ask",
            extract_confidence=0.4,
            response_text="Missing required: contact",
            llm_used=True,
            tool_result=None,
        )

    def fake_continue_ask_merge_and_log(
        prior, original, follow_up, input_mode, settings_arg, **kwargs
    ):
        from intentifier.logging_tsv import append_run

        assert prior.route == "ask"
        assert original == "Call"
        assert follow_up == "Mom"
        assert input_mode == "type"
        append_run(
            settings_arg.results_dir,
            embedder=settings_arg.embedder,
            embedding_model=settings_arg.embedding_model,
            comparison_method=settings_arg.comparison_method,
            input_mode=input_mode,
            input_text=follow_up,
            predicted_capability=prediction.capability_id,
            capability_distance=prediction.capability_distance,
            top3_capabilities=list(prediction.capability_top_k),
            predicted_intent=prediction.intent_id,
            distance=prediction.distance,
            top3_intents=list(prediction.top_k),
            embed_ms=prediction.embed_ms,
            classify_ms=prediction.classify_ms,
            total_ms=prediction.total_ms,
            args_json='{"contact":"Mom"}',
            missing_required="",
            extract_confidence="0.9",
            route="direct",
            tool_action="communication.call",
            llm_used="false",
            response_text='Invoked communication.call with {"contact":"Mom"}',
        )
        return _decision(
            prediction,
            complete,
            route="direct",
            extract_confidence=0.9,
            response_text='Invoked communication.call with {"contact":"Mom"}',
            llm_used=False,
            tool_result={"ok": True},
        )

    monkeypatch.setattr(
        "intentifier.tui.screens.type.classify_and_log",
        fake_classify_and_log,
    )
    monkeypatch.setattr(
        "intentifier.tui.screens.type.continue_ask_merge_and_log",
        fake_continue_ask_merge_and_log,
    )

    app = IntentifierApp()
    async with app.run_test() as pilot:
        await pilot.pause()
        await pilot.press("t")
        await pilot.pause()
        screen = pilot.app.screen
        assert isinstance(screen, TypeScreen)

        screen.query_one("#probe-input").value = "Call"
        await pilot.click("#btn-classify")
        await pilot.app.workers.wait_for_complete()
        await pilot.pause()

        assert "Awaiting follow-up" in str(screen.query_one("#type-status").render())
        assert screen._ask_pending is not None
        assert "route: ask" in str(screen.query_one("#result-route").render())

        screen.query_one("#probe-input").value = "Mom"
        await pilot.click("#btn-classify")
        await pilot.app.workers.wait_for_complete()
        await pilot.pause()

        assert screen._ask_pending is None
        assert "route: direct" in str(screen.query_one("#result-route").render())
        assert "contact=Mom" in str(screen.query_one("#result-args").render())
        assert "Done" in str(screen.query_one("#type-status").render())

        rows = (tmp_path / "results" / "runs.tsv").read_text(encoding="utf-8").splitlines()
        assert len(rows) == 3  # header + ask + follow-up
        assert "\tCall\t" in rows[1]
        assert "\task\t" in rows[1]
        assert "\tMom\t" in rows[2]
        assert "\tdirect\t" in rows[2]


async def test_type_ask_new_probe_reclassifies(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """While awaiting ask follow-up, a new-command utterance fresh-classifies."""
    settings = _settings(tmp_path)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        "intentifier.tui.screens.type.Settings.load",
        lambda env_path=None: settings,
    )
    ask_pred = Prediction(
        capability_id="profile",
        capability_distance=0.5,
        capability_top_k=[("profile", 0.5)],
        intent_id="save_name",
        distance=0.6,
        top_k=[("save_name", 0.6)],
        embed_ms=1.0,
        classify_ms=0.1,
        total_ms=1.1,
    )
    nav_pred = Prediction(
        capability_id="navigation",
        capability_distance=0.1,
        capability_top_k=[("navigation", 0.1)],
        intent_id="navigate_direct",
        distance=0.1,
        top_k=[("navigate_direct", 0.1)],
        embed_ms=1.0,
        classify_ms=0.1,
        total_ms=1.1,
    )
    calls: list[str] = []

    def fake_classify_and_log(text, input_mode, settings_arg, **kwargs):
        calls.append(text)
        if "take me" in text.lower():
            return _decision(
                nav_pred,
                ArgsResult(
                    intent_id="navigate_direct",
                    cara_action="navigation.navigate",
                    args={"destination": "Koramangala"},
                    missing_required=(),
                    rule_strength=0.9,
                ),
                route="direct",
                extract_confidence=0.9,
                response_text='Invoked navigation.navigate with {"destination":"Koramangala"}',
                llm_used=False,
                tool_result={"ok": True},
            )
        return _decision(
            ask_pred,
            ArgsResult(
                intent_id="save_name",
                cara_action="profile.save_name",
                args={},
                missing_required=("name",),
                rule_strength=0.3,
            ),
            route="ask",
            extract_confidence=0.3,
            response_text="Missing required: name",
            llm_used=True,
            tool_result=None,
        )

    def boom_merge(*_a, **_k):
        raise AssertionError("sticky merge must not run for new-probe follow-up")

    monkeypatch.setattr(
        "intentifier.tui.screens.type.classify_and_log",
        fake_classify_and_log,
    )
    monkeypatch.setattr(
        "intentifier.tui.screens.type.continue_ask_merge_and_log",
        boom_merge,
    )

    app = IntentifierApp()
    async with app.run_test() as pilot:
        await pilot.pause()
        await pilot.press("t")
        await pilot.pause()
        screen = pilot.app.screen
        assert isinstance(screen, TypeScreen)

        screen.query_one("#probe-input").value = "save something"
        await pilot.click("#btn-classify")
        await pilot.app.workers.wait_for_complete()
        await pilot.pause()
        assert screen._ask_pending is not None

        screen.query_one("#probe-input").value = "take me Koramangala"
        await pilot.click("#btn-classify")
        await pilot.app.workers.wait_for_complete()
        await pilot.pause()

        assert calls == ["save something", "take me Koramangala"]
        assert screen._ask_pending is None
        assert "navigate_direct" in str(screen.query_one("#result-intent").render())
        assert "destination=Koramangala" in str(screen.query_one("#result-args").render())


def test_looks_like_new_probe() -> None:
    from intentifier.tui.screens.type import looks_like_new_probe

    assert looks_like_new_probe("take me Koramangala")
    assert looks_like_new_probe("How far is Cubbon Park?")
    assert looks_like_new_probe("play Believer on Spotify")
    assert not looks_like_new_probe("Mom")
    assert not looks_like_new_probe("Salman")


async def test_type_classify_passes_session_kwargs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    settings = _settings(tmp_path)
    monkeypatch.chdir(tmp_path)
    session = _fake_session(settings)
    prediction = Prediction(
        capability_id="navigation",
        capability_distance=0.04,
        capability_top_k=[("navigation", 0.04)],
        intent_id="distance",
        distance=0.05,
        top_k=[("distance", 0.05)],
        embed_ms=1.0,
        classify_ms=0.1,
        total_ms=1.1,
    )
    seen: dict[str, object] = {}

    def fake_classify_and_log(text, input_mode, settings_arg, **kwargs):
        seen["settings"] = settings_arg
        seen["embedder"] = kwargs.get("embedder")
        seen["bundle"] = kwargs.get("bundle")
        seen["artifacts_dir"] = kwargs.get("artifacts_dir")
        seen["intents_path"] = kwargs.get("intents_path")
        seen["nlp"] = kwargs.get("nlp")
        return _decision(prediction, SLICE_ARGS)

    monkeypatch.setattr(
        "intentifier.tui.screens.type.classify_and_log",
        fake_classify_and_log,
    )

    app = IntentifierApp(session=session)
    async with app.run_test() as pilot:
        await pilot.pause()
        await pilot.press("t")
        await pilot.pause()
        screen = pilot.app.screen
        assert isinstance(screen, TypeScreen)
        screen.query_one("#probe-input").value = "hello"
        await pilot.click("#btn-classify")
        await pilot.app.workers.wait_for_complete()
        await pilot.pause()
        assert "Done" in str(screen.query_one("#type-status").render())

    assert seen["settings"] is session.settings
    assert seen["embedder"] is session.embedder
    assert seen["bundle"] is session.bundle
    assert seen["artifacts_dir"] == session.artifacts_dir
    assert seen["intents_path"] == session.intents_path
    assert seen["nlp"] is session.nlp


async def test_type_classify_error(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    settings = _settings(tmp_path)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        "intentifier.tui.screens.type.Settings.load",
        lambda env_path=None: settings,
    )

    def boom(*args, **kwargs):
        raise ClassifyError("artifacts missing")

    monkeypatch.setattr("intentifier.tui.screens.type.classify_and_log", boom)

    app = IntentifierApp()
    async with app.run_test() as pilot:
        await pilot.pause()
        await pilot.press("t")
        await pilot.pause()
        screen = pilot.app.screen
        assert isinstance(screen, TypeScreen)
        screen.query_one("#probe-input").value = "hello"
        await pilot.click("#btn-classify")
        await pilot.app.workers.wait_for_complete()
        await pilot.pause()
        status = str(screen.query_one("#type-status").render())
        assert "Error:" in status
        assert "artifacts missing" in status
