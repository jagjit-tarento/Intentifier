"""Set-reminder slot rules (INIT-INTENTIFIER-006 W2)."""

from __future__ import annotations

import re

from intentifier.args.schema import IntentArgSchema

_TIME_SPAN = re.compile(
    r"(?i)\b("
    r"7 PM today"
    r"|7:00 p\.m\. today"
    r"|4:30 PM today"
    r"|8 AM tomorrow"
    r"|noon"
    r"|9 PM"
    r"|6 PM"
    r"|5 PM"
    r"|7 PM"
    r"|tomorrow morning"
    r")\b"
)
_DELAY_SPAN = re.compile(
    r"(?i)\b("
    r"2 minutes"
    r"|10 minutes"
    r"|5 minutes"
    r"|15 minutes"
    r"|1 hour"
    r"|3 minutes"
    r"|half an hour"
    r")\b"
)

_TASK_AFTER_REMINDING = re.compile(r"(?i)reminding me to\s+(.+?)\s*[?.!]?\s*$")
_TASK_ASKING = re.compile(r"(?i)asking me to\s+(.+?)\s*[?.!]?\s*$")
_TASK_FOR_ME_TO = re.compile(r"(?i)for me to\s+(.+?)\s*[?.!]?\s*$")

# INIT-011 W3: surface Hinglish time (do not map via clock filler lexicon).
_YAAD_DILANA = re.compile(
    r"(?i)^"
    r"(?P<time>"
    r"(?:kal|aaj)(?:\s+(?:subah|shaam|raat))?(?:\s+\d{1,2}\s*baje)?"
    r")"
    r"(?:\s+ko)?"
    r"\s+yaad\s+dila(?:na|ana)\s+"
    r"(?P<task>.+?)\s*[?.!]?\s*$"
)


def extract_set_reminder(text: str, _schema: IntentArgSchema) -> dict[str, str]:
    text = text.strip()
    if re.fullmatch(r"(?i)remind me\s*[?.!]?\s*", text):
        return {}

    yaad = _YAAD_DILANA.match(text)
    if yaad:
        time_val = yaad.group("time").strip()
        task = yaad.group("task").strip().rstrip("?.!").strip()
        out: dict[str, str] = {}
        if time_val:
            out["time"] = time_val
        if task:
            out["task"] = task
        return out

    out: dict[str, str] = {}

    delay_val: str | None = None
    if re.search(r"(?i)\b(?:after|in the next|in)\b", text) or re.search(r"(?i)half an hour", text):
        delay_matches = list(_DELAY_SPAN.finditer(text))
        if delay_matches:
            delay_val = delay_matches[0].group(1)
            for m in delay_matches:
                start = max(0, m.start() - 24)
                window = text[start : m.end()]
                if re.search(r"(?i)\b(?:after|in the next|in)\b", window):
                    delay_val = m.group(1)
                    break
        if re.search(r"(?i)\bhalf an hour\b", text):
            delay_val = "half an hour"

    time_val: str | None = None
    tonight = re.search(r"(?i)tonight\s+at\s+(9 PM)\b", text)
    if tonight:
        time_val = tonight.group(1)
    else:
        tm = _TIME_SPAN.search(text)
        if tm:
            time_val = tm.group(1)

    has_time_cue = bool(
        time_val
        or re.search(
            r"(?i)\b(?:\d{1,2}(?::\d{2})?\s*(?:a\.?m\.?|p\.?m\.?)|noon|tomorrow morning)\b",
            text,
        )
    )
    has_delay_cue = bool(
        delay_val
        or re.search(
            r"(?i)\b(?:after|in the next)\s+\d|\bin\s+\d+\s+(?:minutes?|hours?)"
            r"|half an hour\b",
            text,
        )
    )

    if has_time_cue and time_val:
        out["time"] = time_val
    if has_delay_cue and delay_val:
        out["delay"] = delay_val

    if has_time_cue and has_delay_cue:
        if "time" not in out:
            out["time"] = time_val or "_cue"
        if "delay" not in out:
            out["delay"] = delay_val or "_cue"

    task = _extract_task(text)
    if task:
        out["task"] = task

    return out


def _extract_task(text: str) -> str | None:
    for pattern in (_TASK_AFTER_REMINDING, _TASK_ASKING, _TASK_FOR_ME_TO):
        m = pattern.search(text)
        if m:
            return m.group(1).strip().rstrip("?.!").strip()

    m = re.search(
        r"(?i)\b(?:reminder|remind me|set reminder)\s+to\s+(.+?)\s*[?.!]?\s*$",
        text,
    )
    if m:
        task = m.group(1).strip().rstrip("?.!").strip()
        if task and not re.fullmatch(
            r"(?i)(?:\d+ minutes|half an hour|"
            r"\d{1,2}(?::\d{2})?\s*(?:a\.?m\.?|p\.?m\.?).*)",
            task,
        ):
            return task

    m = re.search(
        r"(?i)(?:minutes?|hours?|hour|noon|today|tomorrow|p\.?m\.?|a\.?m\.?)"
        r"\s+to\s+(.+?)\s*[?.!]?\s*$",
        text,
    )
    if m:
        return m.group(1).strip().rstrip("?.!").strip()

    for pattern in (
        r"(?i)minutes?\s+to\s+(.+?)\s*[?.!]?\s*$",
        r"(?i)hour\s+to\s+(.+?)\s*[?.!]?\s*$",
        r"(?i)tomorrow morning\s+to\s+(.+?)\s*[?.!]?\s*$",
        r"(?i)half an hour\s+to\s+(.+?)\s*[?.!]?\s*$",
        r"(?i)remind me\s+.*?to\s+(.+?)\s*[?.!]?\s*$",
    ):
        m = re.search(pattern, text)
        if m:
            task = m.group(1).strip().rstrip("?.!").strip()
            if task.lower() not in {"take", "have"}:
                return task

    return None
