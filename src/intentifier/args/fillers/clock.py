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


def fill_clock_or_datetime(text: str, _arg: ArgDef, *, name: str = "") -> str | None:
    del name
    text = text.strip()
    if get_extract_engine() == "spacy":
        nlp = get_extract_nlp()
        if nlp is not None:
            hit = first_time(nlp(text))
            if hit:
                return re.sub(r"(?i)^at\s+", "", hit).strip() or None
    m = _WHEN.search(text)
    if not m:
        return None
    value = m.group(1).strip()
    value = re.sub(r"(?i)^at\s+", "", value).strip()
    return value or None
