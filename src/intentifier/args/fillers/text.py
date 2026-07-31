"""Text-type filler (query, contact, place_type, flight, etc.)."""

from __future__ import annotations

import re

from intentifier.args.engine_ctx import get_extract_engine, get_extract_nlp
from intentifier.args.schema import ArgDef
from intentifier.args.spacy_fill import first_person

_CALL = re.compile(r"(?i)^(?:please\s+)?call\s+(.+?)\s*[?.!]?\s*$")
_FIND_NEAR = re.compile(
    r"(?i)^(?:find|show(?:\s+me)?|which is the nearest|where's|where is)\s+(.+?)"
    r"(?:\s+near(?:\s+me)?|\s+nearby|\s+around me)?\s*[?.!]?\s*$"
)
_SUGGEST_TYPE = re.compile(
    r"(?i)^(?:please\s+)?(?:suggest|find|show(?:\s+me)?)\s+(?:some\s+|good\s+|nearby\s+)*"
    r"(.+?)(?:\s+around me|\s+near(?:\s+me)?|\s+nearby)?\s*[?.!]?\s*$"
)
_PLAY = re.compile(r"(?i)^(?:can you (?:please )?|please )?(?:play|suggest)\s+(.+?)\s*[?.!]?\s*$")
_FLIGHT = re.compile(r"(?i)\b(?:flight|train)\s+([A-Z]{0,2}\s?\d{2,4}|[A-Za-z][\w\s]+Express)\b")
_ON_ROUTE = re.compile(
    r"(?i)(?:find|suggest|show)\s+(?:me\s+)?(?:some\s+)?(.+?)\s+"
    r"(?:on the way|along (?:my )?route|in between)\b"
)
_SAVE_AS = re.compile(
    r"(?i)(?:save|set)\s+(?:my\s+)?(?:favorite\s+)?(?:\w+\s+)?as\s+(.+?)\s*[?.!]?\s*$"
)
_LANGUAGE = re.compile(
    r"(?i)(?:language\s+(?:to|as)\s+|speak\s+|in\s+)(english|hindi|kannada|tamil|telugu|"
    r"malayalam|french|spanish|german|japanese|korean|chinese)\b"
)
_NAME_IS = re.compile(r"(?i)(?:my name is|call me|i am|i'm)\s+(.+?)\s*[?.!]?\s*$")

_PLACE_TYPES = (
    "charging stations",
    "ev charging stations",
    "petrol pump",
    "restaurants",
    "restaurant",
    "hospitals",
    "hospital",
    "atms",
    "atm",
    "metro",
    "train stations",
    "parking",
)


def _clean(value: str) -> str | None:
    value = value.strip().rstrip("?.!,").strip()
    value = re.sub(r"\s+", " ", value)
    if not value:
        return None
    value = re.sub(
        r"(?i)^(some|good|nearby|the nearest|nearest|a|an|the)\s+",
        "",
        value,
    ).strip()
    return value or None


def fill_text(text: str, arg: ArgDef, *, name: str = "") -> str | None:
    text = text.strip()
    name = (name or arg.name).lower()

    if name == "contact":
        if get_extract_engine() == "spacy":
            nlp = get_extract_nlp()
            if nlp is not None:
                person = first_person(nlp(text))
                if person:
                    return _clean(person)
        m = _CALL.match(text)
        if m:
            return _clean(m.group(1))
        return None

    if name == "place_type":
        lower = text.lower()
        for pt in _PLACE_TYPES:
            if pt in lower:
                return pt
        m = _ON_ROUTE.search(text) or _SUGGEST_TYPE.match(text)
        if m:
            return _clean(m.group(1))
        return None

    if name == "query":
        m = _FIND_NEAR.match(text)
        if m:
            return _clean(m.group(1))
        m = _PLAY.match(text)
        if m:
            q = _clean(m.group(1))
            if q and not q.lower().startswith("my favorite"):
                return q
        # live_data / trivia — take utterance as query when clearly interrogative
        if text.endswith("?") and len(text.split()) >= 3:
            return text.rstrip("?").strip()
        return None

    if name == "flight":
        m = _FLIGHT.search(text)
        if m:
            return _clean(m.group(1))
        return None

    if name == "topic":
        m = re.search(r"(?i)(?:about|podcast(?:s)?(?:\s+about)?)\s+(.+?)\s*[?.!]?\s*$", text)
        if m:
            return _clean(m.group(1))
        return None

    if name in {"preference", "name", "language"}:
        if name == "language":
            m = _LANGUAGE.search(text)
            if m:
                return _clean(m.group(1))
        if name == "name":
            m = _NAME_IS.search(text)
            if m:
                return _clean(m.group(1))
        m = _SAVE_AS.search(text)
        if m:
            return _clean(m.group(1))
        return None

    if name == "stops":
        m = re.search(r"(?i)\bvia\s+(.+?)(?:\s+to\s+|\s*[?.!]?\s*$)", text)
        if m:
            return _clean(m.group(1))
        return None

    if name == "candidate":
        m = re.search(r"(?i)\bcandidate\s+(\d+|[A-Za-z].+?)\s*[?.!]?\s*$", text)
        if m:
            return _clean(m.group(1))
        return None

    if name == "command":
        m = re.search(r"(?i)(?:turn|switch|enable|disable)\s+(.+?)\s*[?.!]?\s*$", text)
        if m:
            return _clean(m.group(1))
        return None

    if name == "task":
        # leave reminder task to strong rule; light pattern for cancel/location reminder
        m = re.search(
            r"(?i)(?:cancel|delete).*reminder(?:\s+about|\s+for)?\s+(.+?)\s*[?.!]?\s*$", text
        )
        if m:
            return _clean(m.group(1))
        return None

    if name == "relationship":
        m = re.search(r"(?i)\b(my|as)\s+(wife|husband|mom|dad|friend|girlfriend|boyfriend)\b", text)
        if m:
            return m.group(2).lower()
        return None

    return None
