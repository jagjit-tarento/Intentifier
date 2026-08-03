"""Unit tests for optional spaCy extract path (INIT-009)."""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from intentifier.args.engine_ctx import extract_context
from intentifier.args.fillers.clock import fill_clock_or_datetime
from intentifier.args.fillers.place import fill_place
from intentifier.args.fillers.text import fill_text
from intentifier.args.schema import ArgDef
from intentifier.args.spacy_nlp import SpacyUnavailableError, get_spacy_nlp, reset_spacy_cache


def _ent(text: str, label: str) -> SimpleNamespace:
    return SimpleNamespace(text=text, label_=label)


def _token(text: str, dep: str, children: list | None = None, left: int = 0, right: int = 0):
    tok = SimpleNamespace(
        text=text,
        dep_=dep,
        children=children or [],
        left_edge=SimpleNamespace(i=left),
        right_edge=SimpleNamespace(i=right),
    )
    return tok


class _FakeDoc:
    def __init__(self, ents: list, tokens: list | None = None, text: str = ""):
        self.ents = ents
        self._tokens = tokens or []
        self.text = text

    def __iter__(self):
        return iter(self._tokens)

    def __getitem__(self, item):
        if isinstance(item, slice):
            return SimpleNamespace(text=self.text[item] if self.text else "Indiranagar")
        raise TypeError(item)


def test_regex_engine_unchanged_place() -> None:
    arg = ArgDef(name="destination", type="place", required=True, omit=False)
    with extract_context(engine="regex", nlp=None):
        assert fill_place("navigate to Indiranagar", arg, name="destination") == "Indiranagar"


def test_spacy_place_uses_entity_when_engine_spacy() -> None:
    arg = ArgDef(name="destination", type="place", required=True, omit=False)
    doc = _FakeDoc(ents=[_ent("Koramangala", "GPE")], text="take me Koramangala")

    class _Nlp:
        def __call__(self, _text: str):
            return doc

    with extract_context(engine="spacy", nlp=_Nlp()):
        assert fill_place("take me Koramangala", arg, name="destination") == "Koramangala"


def test_spacy_clock_uses_date_ent() -> None:
    arg = ArgDef(name="when", type="clock_or_datetime", required=True, omit=False)
    doc = _FakeDoc(ents=[_ent("tomorrow morning", "DATE")])

    class _Nlp:
        def __call__(self, _text: str):
            return doc

    with extract_context(engine="spacy", nlp=_Nlp()):
        assert fill_clock_or_datetime("remind me tomorrow morning", arg) == "tomorrow morning"


def test_spacy_contact_uses_person() -> None:
    arg = ArgDef(name="contact", type="text", required=True, omit=False)
    doc = _FakeDoc(ents=[_ent("Priya", "PERSON")])

    class _Nlp:
        def __call__(self, _text: str):
            return doc

    with extract_context(engine="spacy", nlp=_Nlp()):
        assert fill_text("please dial Priya", arg, name="contact") == "Priya"


def test_spacy_falls_back_to_regex_when_no_ents() -> None:
    arg = ArgDef(name="destination", type="place", required=True, omit=False)
    doc = _FakeDoc(ents=[])

    class _Nlp:
        def __call__(self, _text: str):
            return doc

    with extract_context(engine="spacy", nlp=_Nlp()):
        assert fill_place("navigate to Cubbon Park", arg, name="destination") == "Cubbon Park"


def test_get_spacy_nlp_raises_clearly_without_model(monkeypatch: pytest.MonkeyPatch) -> None:
    reset_spacy_cache()

    def _boom(*_a, **_k):
        raise OSError("model missing")

    try:
        import spacy
    except ImportError:
        with pytest.raises(SpacyUnavailableError, match="not installed"):
            get_spacy_nlp()
        return

    monkeypatch.setattr(spacy, "load", _boom)
    reset_spacy_cache()
    with pytest.raises(SpacyUnavailableError, match="en_core_web_sm"):
        get_spacy_nlp()
    reset_spacy_cache()
