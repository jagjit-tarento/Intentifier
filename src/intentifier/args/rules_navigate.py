"""Navigate-direct slot rules (INIT-INTENTIFIER-006 W2)."""

from __future__ import annotations

import re

from intentifier.args.schema import IntentArgSchema

_NAV_TO = re.compile(
    r"(?i)^(?:can you please |can you |please )?"
    r"(?:navigate(?: me)?(?: to)?|take me to|drive me to|start navigation to)\s+(.+?)\s*[?.!]?\s*$"
)
_TAKE_ME = re.compile(r"(?i)^(?:please )?take me\s+(?!to\b)(.+?)\s*[?.!]?\s*$")
_LETS_GO = re.compile(r"(?i)^(?:please )?(?:let'?s|lets)\s+go(?:\s+to)?\s+(.+?)\s*[?.!]?\s*$")
_GO_TO = re.compile(
    r"(?i)^(?:please |can you )?(?:go to|head to|head towards|route me(?:\s+to)?)\s+"
    r"(.+?)\s*[?.!]?\s*$"
)
_NAV_HOME = re.compile(r"(?i)^(?:please )?navigate me home\s*[?.!]?\s*$")
_BARE_NAV = re.compile(r"(?i)^(?:can you )?navigate(?: me)?\s*[?.!]?\s*$")
_START_NAV_BARE = re.compile(r"(?i)^start navigation\s*[?.!]?\s*$")

# INIT-011 W3: Latin Hinglish (preserve utterance case).
_MUJHE_LE_CHALO = re.compile(r"(?i)^mujhe\s+(.+?)\s+le\s+chalo\s*[?.!]?\s*$")
_LE_CHALO = re.compile(r"(?i)^le\s+chalo\s+(.+?)\s*[?.!]?\s*$")
_CHALO = re.compile(r"(?i)^chalo\s+(.+?)\s*[?.!]?\s*$")

_INVALID_DEST = frozenset({"there", "here"})


def extract_navigate_direct(text: str, _schema: IntentArgSchema) -> dict[str, str]:
    text = text.strip()
    if _NAV_HOME.match(text):
        return {"destination": "home"}
    if _BARE_NAV.match(text) or _START_NAV_BARE.match(text):
        return {}

    match = (
        _MUJHE_LE_CHALO.match(text)
        or _LE_CHALO.match(text)
        or _CHALO.match(text)
        or _NAV_TO.match(text)
        or _TAKE_ME.match(text)
        or _LETS_GO.match(text)
        or _GO_TO.match(text)
    )
    if not match:
        return {}

    dest = match.group(1).strip().rstrip("?.!").strip()
    if not dest or dest.lower() in _INVALID_DEST:
        return {}
    return {"destination": dest}
