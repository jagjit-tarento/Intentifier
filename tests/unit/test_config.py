"""Unit tests for Settings / .env loading."""

from __future__ import annotations

from pathlib import Path

import pytest

from intentifier.config import ConfigError, Settings


def _write_env(path: Path, body: str) -> Path:
    path.write_text(body, encoding="utf-8")
    return path


HF_ENV = """\
EMBEDDER=hf
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
COMPARISON_METHOD=cosine_distance
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_API_KEY=
INTENTS_PATH=data/intents.yaml
SENTENCES_PATH=data/sentences.txt
ARTIFACTS_DIR=artifacts
RESULTS_DIR=results
VERIFY_HF=1
"""


def test_missing_env_file_fails(tmp_path: Path) -> None:
    with pytest.raises(ConfigError, match="Required .env file not found"):
        Settings.load(tmp_path / "nope.env")


def test_hf_allows_empty_api_key(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    for key in (
        "EMBEDDER",
        "EMBEDDING_MODEL",
        "COMPARISON_METHOD",
        "OPENAI_API_KEY",
        "INTENTS_PATH",
        "SENTENCES_PATH",
        "TUI_PRELOAD",
    ):
        monkeypatch.delenv(key, raising=False)
    env = _write_env(tmp_path / ".env", HF_ENV)
    settings = Settings.load(env)
    assert settings.embedder == "hf"
    assert settings.openai_api_key == ""
    assert settings.intents_path == Path("data/intents.yaml")
    assert settings.tui_preload is True
    assert settings.route_confidence_tau == 0.75
    assert settings.route_intent_margin_min == 0.05
    assert settings.route_capability_margin_min == 0.05
    assert settings.tool_port == "fake"
    assert settings.llm_port == "fake"
    assert settings.place_resolve_port == "fake"


def test_extract_engine_defaults_regex(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("EXTRACT_ENGINE", raising=False)
    env = _write_env(tmp_path / ".env", HF_ENV)
    assert Settings.load(env).extract_engine == "regex"


def test_extract_engine_spacy(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("EXTRACT_ENGINE", raising=False)
    env = _write_env(tmp_path / ".env", HF_ENV + "EXTRACT_ENGINE=spacy\n")
    assert Settings.load(env).extract_engine == "spacy"


def test_extract_engine_hybrid(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("EXTRACT_ENGINE", raising=False)
    env = _write_env(tmp_path / ".env", HF_ENV + "EXTRACT_ENGINE=hybrid\n")
    assert Settings.load(env).extract_engine == "hybrid"


def test_extract_engine_invalid(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("EXTRACT_ENGINE", raising=False)
    env = _write_env(tmp_path / ".env", HF_ENV + "EXTRACT_ENGINE=flair\n")
    with pytest.raises(ConfigError, match="EXTRACT_ENGINE"):
        Settings.load(env)


def test_tui_preload_off(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("TUI_PRELOAD", raising=False)
    body = HF_ENV + "TUI_PRELOAD=0\n"
    env = _write_env(tmp_path / ".env", body)
    assert Settings.load(env).tui_preload is False


def test_route_thresholds_override(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    for key in (
        "ROUTE_CONFIDENCE_TAU",
        "ROUTE_INTENT_MARGIN_MIN",
        "ROUTE_CAPABILITY_MARGIN_MIN",
        "ROUTE_STRONG_COMPLETE_BOOST",
        "ROUTE_ABSTAIN_DISTANCE_MAX",
    ):
        monkeypatch.delenv(key, raising=False)
    body = (
        HF_ENV
        + "ROUTE_CONFIDENCE_TAU=0.8\n"
        + "ROUTE_INTENT_MARGIN_MIN=0.1\n"
        + "ROUTE_CAPABILITY_MARGIN_MIN=0.2\n"
        + "ROUTE_STRONG_COMPLETE_BOOST=0.2\n"
        + "ROUTE_ABSTAIN_DISTANCE_MAX=0.4\n"
    )
    env = _write_env(tmp_path / ".env", body)
    settings = Settings.load(env)
    assert settings.route_confidence_tau == 0.8
    assert settings.route_intent_margin_min == 0.1
    assert settings.route_capability_margin_min == 0.2
    assert settings.route_strong_complete_boost == 0.2
    assert settings.route_abstain_distance_max == 0.4


def test_bad_tool_port_rejected(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("TOOL_PORT", raising=False)
    body = HF_ENV + "TOOL_PORT=cara_http\n"
    env = _write_env(tmp_path / ".env", body)
    with pytest.raises(ConfigError, match="Invalid TOOL_PORT"):
        Settings.load(env)


def test_bad_llm_port_rejected(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("LLM_PORT", raising=False)
    body = HF_ENV + "LLM_PORT=magic_llm\n"
    env = _write_env(tmp_path / ".env", body)
    with pytest.raises(ConfigError, match="Invalid LLM_PORT"):
        Settings.load(env)


def test_llm_openai_compat_requires_api_key(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    for key in ("LLM_PORT", "OPENAI_API_KEY"):
        monkeypatch.delenv(key, raising=False)
    body = HF_ENV + "LLM_PORT=openai_compat\n"
    env = _write_env(tmp_path / ".env", body)
    with pytest.raises(ConfigError, match="OPENAI_API_KEY"):
        Settings.load(env)


def test_llm_openai_compat_loads_model(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    for key in ("LLM_PORT", "OPENAI_API_KEY", "LLM_MODEL"):
        monkeypatch.delenv(key, raising=False)
    body = HF_ENV + "LLM_PORT=openai_compat\nOPENAI_API_KEY=sk-test\nLLM_MODEL=gpt-test\n"
    env = _write_env(tmp_path / ".env", body)
    settings = Settings.load(env)
    assert settings.llm_port == "openai_compat"
    assert settings.llm_model == "gpt-test"


def test_openai_compat_requires_api_key(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    for key in ("EMBEDDER", "OPENAI_API_KEY"):
        monkeypatch.delenv(key, raising=False)
    body = HF_ENV.replace("EMBEDDER=hf", "EMBEDDER=openai_compat")
    env = _write_env(tmp_path / ".env", body)
    with pytest.raises(ConfigError, match="OPENAI_API_KEY"):
        Settings.load(env)


def test_bad_embedder_rejected(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("EMBEDDER", raising=False)
    body = HF_ENV.replace("EMBEDDER=hf", "EMBEDDER=magic")
    env = _write_env(tmp_path / ".env", body)
    with pytest.raises(ConfigError, match="Invalid EMBEDDER"):
        Settings.load(env)


def test_bad_comparison_method_rejected(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("COMPARISON_METHOD", raising=False)
    body = HF_ENV.replace("COMPARISON_METHOD=cosine_distance", "COMPARISON_METHOD=euclidean")
    env = _write_env(tmp_path / ".env", body)
    with pytest.raises(ConfigError, match="Invalid COMPARISON_METHOD"):
        Settings.load(env)
