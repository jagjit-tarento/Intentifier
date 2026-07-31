"""S5/S6 floor units for INIT-008 W4 boost + abstain."""

from __future__ import annotations

from pathlib import Path

import pytest

from intentifier.args.types import ArgsResult
from intentifier.classify import Prediction
from intentifier.config import Settings
from intentifier.eval.assistant_suite import load_assistant_eval
from intentifier.eval.route_metrics import (
    direct_rate,
    gold_route_class_to_runtime,
    runtime_route_to_class,
    wrong_tool_rate,
)
from intentifier.llm import FakeLlmPort
from intentifier.pipeline import classify_and_route
from intentifier.response import format_abstain_message
from intentifier.route import (
    ROUTE_ABSTAIN,
    ROUTE_LLM,
    choose_route,
)
from intentifier.tools import FakeToolPort

REPO_ROOT = Path(__file__).resolve().parents[2]
FIXTURE = REPO_ROOT / "tests" / "fixtures" / "assistant_eval.tsv"


def _prediction(
    *,
    intent_id: str,
    capability_id: str,
    intent_top_k: list[tuple[str, float]],
    capability_top_k: list[tuple[str, float]],
) -> Prediction:
    return Prediction(
        capability_id=capability_id,
        capability_distance=capability_top_k[0][1],
        capability_top_k=capability_top_k,
        intent_id=intent_id,
        distance=intent_top_k[0][1],
        top_k=intent_top_k,
        embed_ms=0.0,
        classify_ms=0.0,
        total_ms=0.0,
    )


def _args(*, missing: tuple[str, ...] = (), strength: float = 0.9) -> ArgsResult:
    return ArgsResult(
        intent_id="distance",
        cara_action="navigation.distance",
        args={} if missing else {"destination": "X"},
        missing_required=missing,
        rule_strength=strength,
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
    return Settings.load(env)


def test_route_class_mapping() -> None:
    assert runtime_route_to_class(ROUTE_LLM) == "llm_tool"
    assert gold_route_class_to_runtime("llm_tool") == ROUTE_LLM
    assert gold_route_class_to_runtime("abstain") == ROUTE_ABSTAIN


def test_wrong_tool_rate_math() -> None:
    rate = wrong_tool_rate(
        gold_route_classes=["abstain", "direct", "-", "direct"],
        predicted_intents=["a", "a", "x", "wrong"],
        gold_intents=["a", "a", "x", "b"],
        tool_invoked=[True, True, True, True],
    )
    # labeled: abstain+tool (bad), direct+match (ok), direct+mismatch (bad) → 2/3
    assert rate == pytest.approx(2 / 3)


def test_s5_abstain_and_ask_fixtures() -> None:
    weak = _prediction(
        intent_id="out_of_scope",
        capability_id="unsupported",
        intent_top_k=[("out_of_scope", 0.60), ("live_data", 0.61)],
        capability_top_k=[("unsupported", 0.60), ("knowledge", 0.61)],
    )
    assert choose_route(weak, _args(strength=1.0)) == ROUTE_ABSTAIN

    incomplete = _prediction(
        intent_id="music_play",
        capability_id="media",
        intent_top_k=[("music_play", 0.05), ("pause_media", 0.25)],
        capability_top_k=[("media", 0.05), ("navigation", 0.25)],
    )
    assert choose_route(incomplete, _args(missing=("query",), strength=0.3)) == ROUTE_LLM


def test_s5_suite_gold_abstain_exemplars() -> None:
    rows = load_assistant_eval(FIXTURE)
    classes = {r.route_class for r in rows if r.route_class}
    assert "direct" in classes
    assert "abstain" in classes
    assert "ask" in classes
    assert "llm_tool" in classes
    abstain_rows = [r for r in rows if r.route_class == "abstain"]
    assert abstain_rows
    rate = wrong_tool_rate(
        gold_route_classes=[r.route_class for r in abstain_rows],
        predicted_intents=[r.expected_intent for r in abstain_rows],
        gold_intents=[r.expected_intent for r in abstain_rows],
        tool_invoked=[False] * len(abstain_rows),
    )
    assert rate == 0.0


def test_s5_collision_like_no_wrong_tool(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Weak-margin high-distance wrong leaf → abstain; no tool invoke."""
    settings = _settings(tmp_path)
    monkeypatch.setattr(
        "intentifier.pipeline.classify",
        lambda text, **kwargs: _prediction(
            intent_id="open_audio_settings",
            capability_id="vehicle_settings",
            intent_top_k=[("open_audio_settings", 0.58), ("set_volume", 0.59)],
            capability_top_k=[("vehicle_settings", 0.58), ("media", 0.59)],
        ),
    )
    monkeypatch.setattr(
        "intentifier.pipeline.extract_args",
        lambda text, intent_id, *args, **kwargs: ArgsResult(
            intent_id=intent_id,
            cara_action="vehicle_settings.open_audio_settings",
            args={},
            missing_required=(),
            rule_strength=1.0,
        ),
    )
    fake_tool = FakeToolPort()
    decision = classify_and_route(
        "Set the volume to 50 percent",
        settings,
        tool_port=fake_tool,
        llm_port=FakeLlmPort(),
    )
    assert decision.route == ROUTE_ABSTAIN
    assert fake_tool.call_count == 0
    assert decision.llm_used is False
    assert decision.response_text == format_abstain_message()
    assert decision.prediction.intent_id != "set_volume"


def test_s6_justified_direct_improves_with_boost() -> None:
    """Strong-complete subset: post-boost direct rate meets +10pp or ≥70%."""
    cases = [
        _prediction(
            intent_id="distance",
            capability_id="navigation",
            intent_top_k=[("distance", 0.10), ("eta", 0.22)],
            capability_top_k=[("navigation", 0.10), ("media", 0.22)],
        ),
        _prediction(
            intent_id="distance",
            capability_id="navigation",
            intent_top_k=[("distance", 0.05), ("eta", 0.25)],
            capability_top_k=[("navigation", 0.05), ("media", 0.25)],
        ),
        _prediction(
            intent_id="distance",
            capability_id="navigation",
            intent_top_k=[("distance", 0.05), ("eta", 0.25)],
            capability_top_k=[("navigation", 0.05), ("media", 0.25)],
        ),
    ]
    strengths = [0.9, 0.9, 0.3]
    subset = [(p, s) for p, s in zip(cases, strengths, strict=True) if s >= 0.9]
    pre_routes = [choose_route(p, _args(strength=s), strong_complete_boost=0.0) for p, s in subset]
    post_routes = [
        choose_route(p, _args(strength=s), strong_complete_boost=0.15) for p, s in subset
    ]
    pre = direct_rate(pre_routes)
    post = direct_rate(post_routes)
    assert post >= pre + 0.10 or post >= 0.70
    assert post >= pre
