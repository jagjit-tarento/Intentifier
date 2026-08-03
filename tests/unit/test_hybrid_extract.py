"""Hybrid extract engine: regex-first, spaCy on per-arg miss (INIT-010 W4)."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

from intentifier.args import extract_args, load_arg_schemas
from intentifier.args.engine_ctx import extract_context
from intentifier.args.fillers.clock import fill_clock_or_datetime
from intentifier.args.fillers.place import fill_place
from intentifier.args.fillers.text import fill_text
from intentifier.args.schema import ArgDef

SCHEMAS = Path(__file__).resolve().parents[2] / "data" / "arg_schemas.yaml"


def _ent(text: str, label: str) -> SimpleNamespace:
    return SimpleNamespace(text=text, label_=label)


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


def test_hybrid_place_uses_regex_when_it_hits() -> None:
    arg = ArgDef(name="destination", type="place", required=True, omit=False)
    calls = {"n": 0}

    class _Nlp:
        def __call__(self, _text: str):
            calls["n"] += 1
            return _FakeDoc(ents=[_ent("Koramangala", "GPE")])

    with extract_context(engine="hybrid", nlp=_Nlp()):
        assert fill_place("navigate to Indiranagar", arg, name="destination") == "Indiranagar"
    assert calls["n"] == 0


def test_hybrid_place_uses_spacy_on_regex_miss() -> None:
    arg = ArgDef(name="destination", type="place", required=True, omit=False)
    doc = _FakeDoc(ents=[_ent("Koramangala", "GPE")], text="take me Koramangala")

    class _Nlp:
        def __call__(self, _text: str):
            return doc

    with extract_context(engine="hybrid", nlp=_Nlp()):
        assert fill_place("take me Koramangala", arg, name="destination") == "Koramangala"


def test_hybrid_clock_prefers_regex() -> None:
    arg = ArgDef(name="when", type="clock_or_datetime", required=True, omit=False)
    calls = {"n": 0}

    class _Nlp:
        def __call__(self, _text: str):
            calls["n"] += 1
            return _FakeDoc(ents=[_ent("tomorrow morning", "DATE")])

    with extract_context(engine="hybrid", nlp=_Nlp()):
        assert fill_clock_or_datetime("remind me tomorrow morning", arg) == "tomorrow morning"
    assert calls["n"] == 0


def test_hybrid_contact_prefers_regex_call() -> None:
    arg = ArgDef(name="contact", type="text", required=True, omit=False)
    calls = {"n": 0}

    class _Nlp:
        def __call__(self, _text: str):
            calls["n"] += 1
            return _FakeDoc(ents=[_ent("Priya", "PERSON")])

    with extract_context(engine="hybrid", nlp=_Nlp()):
        assert fill_text("Call Neha", arg, name="contact") == "Neha"
    assert calls["n"] == 0


def test_strong_rule_hybrid_spacy_fills_place_when_rule_misses() -> None:
    """navigate_direct strong regex misses; hybrid place filler recovers via spaCy."""
    bank = load_arg_schemas(SCHEMAS)
    # No to/at/in/for cue — place regex + navigate rules both miss; spaCy title-case hits.
    text = "heading koramangala way"
    empty = extract_args(text, "navigate_direct", bank, extract_engine="regex")
    assert "destination" not in empty.args

    class _Nlp:
        def __call__(self, t: str):
            if "Koramangala" in t:
                return _FakeDoc(ents=[_ent("Koramangala", "GPE")], text=t)
            return _FakeDoc(ents=[], text=t)

    result = extract_args(
        text,
        "navigate_direct",
        bank,
        extract_engine="hybrid",
        nlp=_Nlp(),
    )
    assert result.args.get("destination") == "Koramangala"
    assert result.missing_required == ()


def test_navigate_lets_go_lowercase_fills_destination() -> None:
    bank = load_arg_schemas(SCHEMAS)
    for eng in ("regex", "hybrid", "spacy"):
        result = extract_args(
            "lets go koramangala",
            "navigate_direct",
            bank,
            extract_engine=eng,
        )
        assert result.args.get("destination") == "koramangala"
        assert result.missing_required == ()


def test_spacy_place_titlecases_lowercase_gpe() -> None:
    """spaCy sm misses all-lowercase GPEs — title-case retry recovers."""
    arg = ArgDef(name="destination", type="place", required=True, omit=False)
    calls: list[str] = []

    class _Nlp:
        def __call__(self, text: str):
            calls.append(text)
            if text == "Lets Go Koramangala":
                return _FakeDoc(ents=[_ent("Koramangala", "GPE")], text=text)
            return _FakeDoc(ents=[], text=text)

    with extract_context(engine="spacy", nlp=_Nlp()):
        assert fill_place("lets go koramangala", arg, name="destination") == "Koramangala"
    assert "lets go koramangala" in calls
    assert "Lets Go Koramangala" in calls


def test_strong_rule_regex_engine_does_not_call_spacy_on_miss() -> None:
    bank = load_arg_schemas(SCHEMAS)
    calls = {"n": 0}

    class _Nlp:
        def __call__(self, _text: str):
            calls["n"] += 1
            return _FakeDoc(ents=[_ent("Koramangala", "GPE")])

    result = extract_args(
        "heading koramangala way",
        "navigate_direct",
        bank,
        extract_engine="regex",
        nlp=_Nlp(),
    )
    assert "destination" not in result.args
    assert calls["n"] == 0
