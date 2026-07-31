"""Process-wide runtime session: settings + embedder + artifacts (+ optional spaCy).

Built from ``Settings`` / ``.env`` via the embedder factory so model switches
remain configuration-only. Callers (TUI) may load one session and reuse
``embedder`` + ``bundle`` (+ ``nlp`` when ``EXTRACT_ENGINE`` is ``hybrid`` or ``spacy``)
on every probe.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from intentifier.args.spacy_nlp import SpacyUnavailableError, get_spacy_nlp
from intentifier.artifacts import ArtifactBundle, load_artifacts
from intentifier.classify import ClassifyError, assert_artifacts_match
from intentifier.config import Settings
from intentifier.embedders.base import Embedder
from intentifier.embedders.factory import build_embedder
from intentifier.pipeline import resolve_path


@dataclass(frozen=True)
class RuntimeSession:
    """Warm runtime handles for classify / batch / extract."""

    settings: Settings
    embedder: Embedder
    bundle: ArtifactBundle
    artifacts_dir: Path
    intents_path: Path
    nlp: Any | None = None


def _resolve_intents_path(settings: Settings, bundle: ArtifactBundle, intents_path: Path) -> Path:
    resolved = Path(intents_path)
    if resolved.is_file():
        return resolved
    meta_path = bundle.meta.get("intents_path")
    if meta_path:
        candidate = Path(meta_path)
        if not candidate.is_absolute():
            cwd_candidate = Path.cwd() / candidate
            if cwd_candidate.is_file():
                return cwd_candidate
        elif candidate.is_file():
            return candidate
    if settings.intents_path.is_file():
        return settings.intents_path
    cwd_settings = Path.cwd() / settings.intents_path
    if cwd_settings.is_file():
        return cwd_settings
    return resolved


def _warm_spacy_nlp(settings: Settings) -> Any | None:
    """Load spaCy when engine is hybrid or spacy; soft-miss → None (extract falls back)."""
    if settings.extract_engine not in {"hybrid", "spacy"}:
        return None
    try:
        return get_spacy_nlp()
    except SpacyUnavailableError:
        return None


def load_runtime_session(settings: Settings | None = None) -> RuntimeSession:
    """Load settings (if needed), artifacts, embedder, and optional spaCy nlp.

    Raises ``ClassifyError`` / ``ConfigError`` / ``ValueError`` / ``OSError`` on failure.
    Missing spaCy/model when ``EXTRACT_ENGINE`` is ``hybrid`` or ``spacy`` does **not** raise
    (soft preload).
    """
    active = settings if settings is not None else Settings.load()
    artifacts_dir = resolve_path(active.artifacts_dir)
    intents_hint = resolve_path(active.intents_path)

    try:
        bundle = load_artifacts(artifacts_dir)
    except ValueError as exc:
        raise ClassifyError(str(exc)) from exc

    intents_path = _resolve_intents_path(active, bundle, intents_hint)
    assert_artifacts_match(active, bundle.meta, intents_path)
    embedder = build_embedder(active)
    return RuntimeSession(
        settings=active,
        embedder=embedder,
        bundle=bundle,
        artifacts_dir=artifacts_dir,
        intents_path=intents_path,
        nlp=_warm_spacy_nlp(active),
    )
