"""Application settings loaded from a required .env file."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import dotenv_values

ALLOWED_EMBEDDERS = frozenset({"hf", "openai_compat"})
ALLOWED_COMPARISON_METHODS = frozenset({"cosine_distance"})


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
    }
)


def _require(values: dict[str, str], key: str) -> str:
    if key not in values or values[key] is None or str(values[key]).strip() == "":
        raise ConfigError(f"Missing required config key: {key}")
    return str(values[key])
