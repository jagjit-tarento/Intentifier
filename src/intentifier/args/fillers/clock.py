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


def _regex_clock(text: str) -> str | None:
    m = _WHEN.search(text)
    if not m:
        return None
    value = m.group(1).strip()
    value = re.sub(r"(?i)^at\s+", "", value).strip()
    return value or None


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
