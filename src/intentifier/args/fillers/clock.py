"""Clock / datetime filler (when, time)."""

from __future__ import annotations

import re

from intentifier.args.engine_ctx import get_extract_engine, get_extract_nlp
from intentifier.args.schema import ArgDef
from intentifier.args.spacy_fill import first_time

_WHEN = re.compile(
    r"(?i)\b("
    r"tomorrow(?:\s+morning|\s+evening|\s+night)?"
    r"|today(?:\s+morning|\s+evening)?"
    r"|tonight"
    r"|next\s+(?:week|monday|tuesday|wednesday|thursday|friday|saturday|sunday)"
    r"|\d{1,2}\s*(?::\d{2})?\s*(?:am|pm)"
    r"|at\s+\d{1,2}\s*(?::\d{2})?\s*(?:am|pm)"
    r")\b"
)

# INIT-011 W2: small Hinglish lexicon (reminder strong-rule phrases remain W3).
_HINGLISH_WHEN = re.compile(
    r"(?i)\b("
    r"kal(?:\s+subah|\s+shaam|\s+raat)?"
    r"|aaj(?:\s+subah|\s+shaam|\s+raat)?"
    r"|(?:subah|shaam|raat)"
    r"|\d{1,2}\s*baje"
    r")\b"
)

_HINGLISH_MAP = (
    (re.compile(r"(?i)^kal\s+subah$"), "tomorrow morning"),
    (re.compile(r"(?i)^kal\s+shaam$"), "tomorrow evening"),
    (re.compile(r"(?i)^kal\s+raat$"), "tomorrow night"),
    (re.compile(r"(?i)^kal$"), "tomorrow"),
    (re.compile(r"(?i)^aaj\s+subah$"), "today morning"),
    (re.compile(r"(?i)^aaj\s+shaam$"), "today evening"),
    (re.compile(r"(?i)^aaj\s+raat$"), "tonight"),
    (re.compile(r"(?i)^aaj$"), "today"),
    (re.compile(r"(?i)^subah$"), "morning"),
    (re.compile(r"(?i)^shaam$"), "evening"),
    (re.compile(r"(?i)^raat$"), "night"),
)


def _map_hinglish_clock(raw: str) -> str:
    value = raw.strip()
    m_baje = re.match(r"(?i)^(\d{1,2})\s*baje$", value)
    if m_baje:
        return f"{m_baje.group(1)}:00"
    for pat, canon in _HINGLISH_MAP:
        if pat.match(value):
            return canon
    return value


def _regex_clock(text: str) -> str | None:
    m = _WHEN.search(text)
    if m:
        value = m.group(1).strip()
        value = re.sub(r"(?i)^at\s+", "", value).strip()
        return value or None
    m = _HINGLISH_WHEN.search(text)
    if not m:
        return None
    return _map_hinglish_clock(m.group(1)) or None


def _spacy_clock(text: str) -> str | None:
    nlp = get_extract_nlp()
    if nlp is None:
        return None
    hit = first_time(nlp(text))
    if not hit:
        return None
    return re.sub(r"(?i)^at\s+", "", hit).strip() or None


def fill_clock_or_datetime(text: str, _arg: ArgDef, *, name: str = "") -> str | None:
    del name
    text = text.strip()
    engine = get_extract_engine()
    if engine == "spacy":
        hit = _spacy_clock(text)
        if hit:
            return hit
        return _regex_clock(text)
    if engine == "hybrid":
        hit = _regex_clock(text)
        if hit:
            return hit
        return _spacy_clock(text)
    return _regex_clock(text)
