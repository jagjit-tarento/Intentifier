"""Optional spaCy NLP loader for extract fillers (INIT-009)."""

from __future__ import annotations

from typing import Any

SPACY_MODEL = "en_core_web_sm"

_nlp: Any | None = None
_load_error: str | None = None


class SpacyUnavailableError(RuntimeError):
    """spaCy or model not installed / failed to load."""


def reset_spacy_cache() -> None:
    """Clear cached pipeline (tests)."""
    global _nlp, _load_error
    _nlp = None
    _load_error = None


def spacy_is_available() -> bool:
    """True if ``en_core_web_sm`` can be loaded."""
    try:
        get_spacy_nlp()
        return True
    except SpacyUnavailableError:
        return False


def get_spacy_nlp() -> Any:
    """Return a process-wide ``en_core_web_sm`` pipeline (lazy).

    Disables lemmatizer to save work; keeps tok2vec/tagger/parser/ner.
    """
    global _nlp, _load_error
    if _nlp is not None:
        return _nlp
    if _load_error is not None:
        raise SpacyUnavailableError(_load_error)

    try:
        import spacy
    except ImportError as exc:
        _load_error = (
            "spaCy is not installed. Install with: poetry install --with spacy "
            "&& poetry run python -m spacy download en_core_web_sm"
        )
        raise SpacyUnavailableError(_load_error) from exc

    try:
        _nlp = spacy.load(SPACY_MODEL, disable=["lemmatizer"])
    except OSError as exc:
        _load_error = (
            f"spaCy model {SPACY_MODEL!r} is not installed. "
            f"Run: poetry run python -m spacy download {SPACY_MODEL}"
        )
        raise SpacyUnavailableError(_load_error) from exc
    return _nlp
