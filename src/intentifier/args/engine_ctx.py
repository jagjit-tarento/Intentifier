"""Thread-local extract engine context (INIT-009)."""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from typing import Any

_engine: ContextVar[str] = ContextVar("extract_engine", default="regex")
_nlp: ContextVar[Any | None] = ContextVar("extract_nlp", default=None)


def get_extract_engine() -> str:
    return _engine.get()


def get_extract_nlp() -> Any | None:
    return _nlp.get()


@contextmanager
def extract_context(*, engine: str, nlp: Any | None = None) -> Iterator[None]:
    tok_e = _engine.set(engine)
    tok_n = _nlp.set(nlp)
    try:
        yield
    finally:
        _engine.reset(tok_e)
        _nlp.reset(tok_n)
