"""High-precision lexical intent cues (escape hatch for hard-hierarchy cascades).

Cosine classify alone cannot cover every paraphrase; when a probe clearly matches a
strong navigation / distance / reminder pattern, force capability+intent so extract
runs on the right schema. This is not a soft ML re-rank — only explicit regex gates.
"""

from __future__ import annotations

import re

# (capability_id, intent_id, compiled pattern) — first match wins.
_CUE_SPECS: tuple[tuple[str, str, re.Pattern[str]], ...] = (
    (
        "navigation",
        "distance",
        re.compile(
            r"(?i)(?:"
            r"^\s*(?:(?:hey(?:\s+kara)?|kara|please|can you(?: please)?)"
            r"[,!]?\s+)*"
            r"(?:"
            r"how\s+far\b"
            r"|how\s+long\b.+\b(?:reach|get\s+to|take|cycle|walk|drive)\b"
            r"|how\s+many\s+kilometers?\b"
            r"|what(?:'s|\s+is)\s+the\s+(?:driving\s+)?distance\b"
            r"|distance\s+(?:from|to)\b"
            r"|eta\s+to\b"
            r"|transit\s+time\s+to\b"
            r")"
            # INIT-011 W4/W5: Latin Hinglish (initial or mid-utterance)
            r"|\bkitna\s+door\b"
            r")"
        ),
    ),
    (
        "navigation",
        "navigate_direct",
        re.compile(
            r"(?i)^\s*(?:(?:hey(?:\s+kara)?|kara|please|can you(?: please)?)"
            r"[,!]?\s+)*"
            r"(?:"
            r"take\s+me\b"
            r"|navigate(?:\s+me)?\b"
            r"|drive\s+me\b"
            r"|start\s+navigation\b"
            r"|(?:let'?s|lets)\s+go\b"
            r"|go\s+to\b"
            r"|head\s+to\b"
            r"|head\s+towards\b"
            r"|route\s+me\b"
            # INIT-011 W4: Latin Hinglish (anchored; not bare music "chalao")
            r"|le\s+chalo\b"
            r"|mujhe\s+.+\s+le\s+chalo\b"
            r"|chalo\s+\S+"
            r")"
        ),
    ),
    (
        "reminders",
        "set_reminder",
        re.compile(
            r"(?i)(?:"
            r"^\s*(?:(?:hey(?:\s+kara)?|kara|please|can you(?: please)?)"
            r"[,!]?\s+)*"
            r"(?:"
            r"remind\s+me\b"
            r"|set\s+(?:a\s+|the\s+)?reminder\b"
            r")"
            r"|\byaad\s+dila(?:na|ana)\b"
            r")"
        ),
    ),
    # INIT-012 W3: places type before text so nazdeek/nearest hospital wins.
    (
        "places",
        "places_search_type",
        re.compile(
            r"(?i)(?:"
            r"\b(?:nazdeek|paas(?:\s+mein)?)\s+.+\bkahan\s+hai\b"
            r"|where\s+is\s+the\s+(?:nearest|best)\b"
            r"|where\s+can\s+i\s+find\s+(?:a\s+)?"
            r"(?:petrol(?:\s+pump)?|hospital|restaurants?|atm|metro|parking|"
            r"charging\s+stations?)\b"
            r")"
        ),
    ),
    (
        "places",
        "places_search_text",
        re.compile(
            r"(?i)(?:"
            r"^\s*where(?:'s|\s+is)\s+(?!the\s+(?:nearest|best)\b)"
            r"(?!.+\b(?:hospital|hospitals|petrol(?:\s+pump)?|restaurants?|"
            r"atm|atms|metro|parking|charging)\b)"
            r"|^\s*find\s+(?!nearby\b).+\s+near(?:\s+me)?\s*[?.!]?\s*$"
            r"|\b.+\bkahan\s+hai\b"
            r")"
        ),
    ),
    # INIT-011 W5: P1 high-precision — bank collisions (Tum Hi Ho / place names)
    (
        "media",
        "music_play",
        re.compile(r"(?i)\bgaana\s+chalao\b"),
    ),
    (
        "weather",
        "current_weather",
        re.compile(r"(?i)\bmausam\b"),
    ),
    (
        "weather",
        "rain_forecast",
        re.compile(r"(?i)\bbarish\b"),
    ),
)


def match_intent_cue(text: str) -> tuple[str, str] | None:
    """Return ``(capability_id, intent_id)`` when a high-precision cue matches."""
    stripped = (text or "").strip()
    if not stripped:
        return None
    for capability_id, intent_id, pattern in _CUE_SPECS:
        if pattern.search(stripped):
            return capability_id, intent_id
    return None
