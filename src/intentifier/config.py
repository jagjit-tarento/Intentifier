"""Application settings loaded from a required .env file."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import dotenv_values

ALLOWED_EMBEDDERS = frozenset({"hf", "openai_compat"})
ALLOWED_COMPARISON_METHODS = frozenset({"cosine_distance"})
ALLOWED_TOOL_PORTS = frozenset({"fake"})
ALLOWED_LLM_PORTS = frozenset({"fake", "openai_compat"})
ALLOWED_PLACE_RESOLVE_PORTS = frozenset({"fake"})
ALLOWED_EXTRACT_ENGINES = frozenset({"regex", "hybrid", "spacy"})
DEFAULT_LLM_MODEL = "gpt-4o-mini"
DEFAULT_EXTRACT_ENGINE = "regex"


class ConfigError(ValueError):
    """Invalid or missing configuration."""


@dataclass(frozen=True)
class Settings:
    embedder: str
    embedding_model: str
    comparison_method: str
    openai_base_url: str
    openai_api_key: str
    intents_path: Path
    sentences_path: Path
    artifacts_dir: Path
    results_dir: Path
    verify_hf: bool
    tui_preload: bool
    route_confidence_tau: float
    route_intent_margin_min: float
    route_capability_margin_min: float
    route_strong_complete_boost: float
    route_abstain_distance_max: float
    tool_port: str
    llm_port: str
    llm_model: str
    place_resolve_port: str
    extract_engine: str
    env_path: Path

    @classmethod
    def load(cls, env_path: Path | None = None) -> Settings:
        path = (env_path or Path(".env")).resolve()
        if not path.is_file():
            raise ConfigError(
                f"Required .env file not found at {path}. Copy .env.example to .env and edit."
            )

        raw = {k: v for k, v in dotenv_values(path).items() if v is not None}
        # Allow process env to override .env values for tests / CI-like runs.
        merged = {**raw, **{k: v for k, v in os.environ.items() if k in _ENV_KEYS}}

        embedder = _require(merged, "EMBEDDER").strip()
        if embedder not in ALLOWED_EMBEDDERS:
            raise ConfigError(
                f"Invalid EMBEDDER={embedder!r}; allowed: {sorted(ALLOWED_EMBEDDERS)}"
            )

        comparison_method = _require(merged, "COMPARISON_METHOD").strip()
        if comparison_method not in ALLOWED_COMPARISON_METHODS:
            raise ConfigError(
                f"Invalid COMPARISON_METHOD={comparison_method!r}; "
                f"allowed: {sorted(ALLOWED_COMPARISON_METHODS)}"
            )

        openai_api_key = merged.get("OPENAI_API_KEY", "").strip()
        if embedder == "openai_compat" and not openai_api_key:
            raise ConfigError("OPENAI_API_KEY is required when EMBEDDER=openai_compat")

        verify_hf_raw = merged.get("VERIFY_HF", "1").strip()
        verify_hf = verify_hf_raw not in {"0", "false", "False", "no", "NO"}

        tui_preload_raw = merged.get("TUI_PRELOAD", "1").strip()
        tui_preload = tui_preload_raw not in {"0", "false", "False", "no", "NO"}

        tool_port = merged.get("TOOL_PORT", "fake").strip() or "fake"
        if tool_port not in ALLOWED_TOOL_PORTS:
            raise ConfigError(
                f"Invalid TOOL_PORT={tool_port!r}; allowed: {sorted(ALLOWED_TOOL_PORTS)}"
            )

        llm_port = merged.get("LLM_PORT", "fake").strip() or "fake"
        if llm_port not in ALLOWED_LLM_PORTS:
            raise ConfigError(
                f"Invalid LLM_PORT={llm_port!r}; allowed: {sorted(ALLOWED_LLM_PORTS)}"
            )
        if llm_port == "openai_compat" and not openai_api_key:
            raise ConfigError("OPENAI_API_KEY is required when LLM_PORT=openai_compat")

        llm_model = merged.get("LLM_MODEL", DEFAULT_LLM_MODEL).strip() or DEFAULT_LLM_MODEL

        place_resolve_port = merged.get("PLACE_RESOLVE_PORT", "fake").strip() or "fake"
        if place_resolve_port not in ALLOWED_PLACE_RESOLVE_PORTS:
            raise ConfigError(
                f"Invalid PLACE_RESOLVE_PORT={place_resolve_port!r}; "
                f"allowed: {sorted(ALLOWED_PLACE_RESOLVE_PORTS)}"
            )

        extract_engine = (
            merged.get("EXTRACT_ENGINE", DEFAULT_EXTRACT_ENGINE).strip() or DEFAULT_EXTRACT_ENGINE
        )
        if extract_engine not in ALLOWED_EXTRACT_ENGINES:
            raise ConfigError(
                f"Invalid EXTRACT_ENGINE={extract_engine!r}; "
                f"allowed: {sorted(ALLOWED_EXTRACT_ENGINES)}"
            )

        return cls(
            embedder=embedder,
            embedding_model=_require(merged, "EMBEDDING_MODEL").strip(),
            comparison_method=comparison_method,
            openai_base_url=merged.get("OPENAI_BASE_URL", "https://api.openai.com/v1").strip(),
            openai_api_key=openai_api_key,
            intents_path=Path(_require(merged, "INTENTS_PATH").strip()),
            sentences_path=Path(_require(merged, "SENTENCES_PATH").strip()),
            artifacts_dir=Path(merged.get("ARTIFACTS_DIR", "artifacts").strip()),
            results_dir=Path(merged.get("RESULTS_DIR", "results").strip()),
            verify_hf=verify_hf,
            tui_preload=tui_preload,
            route_confidence_tau=_float_env(merged, "ROUTE_CONFIDENCE_TAU", 0.75),
            route_intent_margin_min=_float_env(merged, "ROUTE_INTENT_MARGIN_MIN", 0.05),
            route_capability_margin_min=_float_env(merged, "ROUTE_CAPABILITY_MARGIN_MIN", 0.05),
            route_strong_complete_boost=_float_env(merged, "ROUTE_STRONG_COMPLETE_BOOST", 0.15),
            route_abstain_distance_max=_float_env(merged, "ROUTE_ABSTAIN_DISTANCE_MAX", 0.55),
            tool_port=tool_port,
            llm_port=llm_port,
            llm_model=llm_model,
            place_resolve_port=place_resolve_port,
            extract_engine=extract_engine,
            env_path=path,
        )


_ENV_KEYS = frozenset(
    {
        "EMBEDDER",
        "EMBEDDING_MODEL",
        "COMPARISON_METHOD",
        "OPENAI_BASE_URL",
        "OPENAI_API_KEY",
        "INTENTS_PATH",
        "SENTENCES_PATH",
        "ARTIFACTS_DIR",
        "RESULTS_DIR",
        "VERIFY_HF",
        "TUI_PRELOAD",
        "ROUTE_CONFIDENCE_TAU",
        "ROUTE_INTENT_MARGIN_MIN",
        "ROUTE_CAPABILITY_MARGIN_MIN",
        "ROUTE_STRONG_COMPLETE_BOOST",
        "ROUTE_ABSTAIN_DISTANCE_MAX",
        "TOOL_PORT",
        "LLM_PORT",
        "LLM_MODEL",
        "PLACE_RESOLVE_PORT",
        "EXTRACT_ENGINE",
    }
)


def _require(values: dict[str, str], key: str) -> str:
    if key not in values or values[key] is None or str(values[key]).strip() == "":
        raise ConfigError(f"Missing required config key: {key}")
    return str(values[key])


def _float_env(values: dict[str, str], key: str, default: float) -> float:
    raw = values.get(key)
    if raw is None or str(raw).strip() == "":
        return default
    try:
        return float(str(raw).strip())
    except ValueError as exc:
        raise ConfigError(f"Invalid {key}={raw!r}; expected a float") from exc
