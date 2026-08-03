"""Distance slot rules (INIT-INTENTIFIER-006 W2)."""

from __future__ import annotations

import re

from intentifier.args.schema import IntentArgSchema

_MODE_WORDS = {
    "driving": "drive",
    "drive": "drive",
    "walk": "walk",
    "walking": "walk",
    "cycle": "cycle",
    "cycling": "cycle",
    "transit": "transit",
}

_FROM_TO = re.compile(r"(?i)(?:distance|how far)\s+from\s+(.+?)\s+to\s+(.+?)\s*[?.!]?\s*$")
_FROM_A_TO_B = re.compile(r"(?i)(?:what is the )?distance from\s+(.+?)\s+to\s+(.+?)\s*[?.!]?\s*$")
_HOW_FAR_FROM_ORIGIN = re.compile(r"(?i)^how far(?:\s+is)?\s+(.+?)\s+from\s+(.+?)\s*[?.!]?\s*$")
# Optional "is" — covers "how far church street" and "how far is church street".
_HOW_FAR_IS = re.compile(r"(?i)^how far(?:\s+is)?\s+(.+?)(?:\s+from here)?\s*[?.!]?\s*$")
_REACH = re.compile(
    r"(?i)^how long (?:would it take(?: me)?|will it take) to reach\s+(.+?)\s*[?.!]?\s*$"
)
_GET_TO = re.compile(r"(?i)^how long will it take to get to\s+(.+?)\s*[?.!]?\s*$")
_KM_TO = re.compile(r"(?i)^how many kilometers is it to\s+(.+?)(?:\s+from here)?\s*[?.!]?\s*$")
_CYCLE_TO = re.compile(r"(?i)^how long would it take to cycle to\s+(.+?)\s*[?.!]?\s*$")
_WALK_TO = re.compile(r"(?i)^how long to walk to\s+(.+?)\s*[?.!]?\s*$")
_DRIVING_DIST = re.compile(r"(?i)^what'?s the driving distance to\s+(.+?)\s*[?.!]?\s*$")
_TRANSIT = re.compile(r"(?i)^transit time to\s+(.+?)\s*[?.!]?\s*$")
_DIST_TO = re.compile(r"(?i)^distance to\s+(.+?)\s*[?.!]?\s*$")
_ETA = re.compile(r"(?i)^eta to\s+(.+?)\s*[?.!]?\s*$")
_HOW_FAR_FROM_TO = re.compile(r"(?i)^how far from\s+(.+?)\s+to\s+(.+?)\s*[?.!]?\s*$")
# INIT-011 W3: "mysore se bangalore kitna door" / "... door hai"
_SE_KITNA_DOOR = re.compile(r"(?i)^(.+?)\s+se\s+(.+?)\s+kitna\s+door(?:\s+hai)?\s*[?.!]?\s*$")

_NO_DEST = re.compile(
    r"(?i)^(?:"
    r"how far is it\s*[?.!]?\s*"
    r"|what is the distance\s*[?.!]?\s*"
    r"|how long will it take\s*[?.!]?\s*"
    r"|distance please\s*"
    r")$"
)


def extract_distance(text: str, _schema: IntentArgSchema) -> dict[str, str]:
    text = text.strip()
    if _NO_DEST.match(text):
        return {}

    out: dict[str, str] = {}

    m = _SE_KITNA_DOOR.match(text)
    if m:
        out["origin"] = m.group(1).strip().rstrip("?.!").strip()
        out["destination"] = m.group(2).strip().rstrip("?.!").strip()
        return {k: v for k, v in out.items() if v}

    m = _FROM_A_TO_B.match(text) or _FROM_TO.match(text) or _HOW_FAR_FROM_TO.match(text)
    if m:
        out["origin"] = m.group(1).strip().rstrip("?.!").strip()
        out["destination"] = m.group(2).strip().rstrip("?.!").strip()
        _maybe_mode(text, out)
        return {k: v for k, v in out.items() if v}

    m = _HOW_FAR_FROM_ORIGIN.match(text)
    if m:
        dest = m.group(1).strip().rstrip("?.!").strip()
        origin = m.group(2).strip().rstrip("?.!").strip()
        if origin.lower() != "here":
            out["origin"] = origin
            out["destination"] = dest
            return out
        # "from here" — destination only; fall through with dest
        text_as_how_far = f"How far is {dest}"
        return extract_distance(text_as_how_far, _schema)

    for pattern, key in (
        (_CYCLE_TO, "cycle"),
        (_WALK_TO, "walk"),
        (_DRIVING_DIST, "drive"),
        (_TRANSIT, "transit"),
    ):
        m = pattern.match(text)
        if m:
            out["destination"] = m.group(1).strip().rstrip("?.!").strip()
            out["mode"] = key
            return out

    for pattern in (_REACH, _GET_TO, _KM_TO, _DIST_TO, _ETA, _HOW_FAR_IS):
        m = pattern.match(text)
        if m:
            dest = m.group(1).strip().rstrip("?.!").strip()
            if dest.lower() in {"it", ""}:
                return {}
            out["destination"] = dest
            _maybe_mode(text, out)
            return out

    return {}


def _maybe_mode(text: str, out: dict[str, str]) -> None:
    lower = text.lower()
    for word, mode in _MODE_WORDS.items():
        if re.search(rf"\b{re.escape(word)}\b", lower):
            out["mode"] = mode
            return
