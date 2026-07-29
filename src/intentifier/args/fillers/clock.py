"""Clock / datetime filler (when, time)."""

from __future__ import annotations

import re

from intentifier.args.schema import ArgDef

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
    m = _WHEN.search(text.strip())
    if not m:
        return None
    value = m.group(1).strip()
    value = re.sub(r"(?i)^at\s+", "", value).strip()
    return value or None
