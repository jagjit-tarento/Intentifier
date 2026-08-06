"""Place-type filler (destination, origin, near, location)."""

from __future__ import annotations

import re

from intentifier.args.engine_ctx import get_extract_engine, get_extract_nlp
from intentifier.args.schema import ArgDef
from intentifier.args.spacy_fill import first_place, pobj_after_prep

_NEAR = re.compile(r"(?i)\b(?:near(?:\s+me)?|around\s+me|nearby)\s*[?.!]?\s*$")
_NEAR_PLACE = re.compile(r"(?i)\bnear\s+(.+?)\s*[?.!]?\s*$")
_KE_PAAS = re.compile(
    r"(?i)\b(.+?)\s+ke\s+paas"
    r"(?:\s+(?:restaurants?|hotels?|cafes?|petrol(?:\s+pump)?|atms?))?"
    r"(?:\s+\w+){0,3}\s*[?.!]?\s*$"
)
# Bare "paas X" / "nazdeek X" — not "ke paas".
_PAAS_OF = re.compile(r"(?i)(?<!ke\s)\b(?:paas|nazdeek)\s+(?:of\s+)?(.+?)\s*[?.!]?\s*$")
_IN_LOC = re.compile(r"(?i)\b(?:in|at|for)\s+([A-Z][\w'-]+(?:\s+[A-Z][\w'-]+){0,3})\b")
_IN_LOC_LOWER = re.compile(
    r"(?i)\b(?:weather|rain|umbrella|uv|alert).*\b(?:in|at|for)\s+([A-Za-z][\w'-]+"
    r"(?:\s+[A-Za-z][\w'-]+){0,2})\b"
)
# Single token before mein (avoids "kal bangalore mein" → "kal bangalore").
_MEIN_LOC = re.compile(r"(?i)\b([A-Za-z][\w'-]+)\s+mein\b")
_MEIN_TIME_SKIP = frozenset({"kal", "aaj", "subah", "shaam", "raat"})
_KA_TRAFFIC = re.compile(r"(?i)\b([A-Za-z][\w'-]+(?:\s+[A-Za-z][\w'-]+){0,2})\s+ka\s+traffic\b")
_TO_PLACE = re.compile(
    r"(?i)\b(?:to|towards)\s+(?!me\b)(.+?)(?:\s+from\s+|\s+via\s+|\s*[?.!]?\s*$)"
)
_FROM_PLACE = re.compile(r"(?i)\bfrom\s+(?!here\b)(.+?)(?:\s+to\s+|\s*[?.!]?\s*$)")
_TIME_IN = re.compile(r"(?i)(?:time|clock)\s+in\s+(.+?)\s*[?.!]?\s*$")
_HOW_FAR_IS = re.compile(r"(?i)^how far is\s+(.+?)(?:\s+from\s+here)?\s*[?.!]?\s*$")
_REACH = re.compile(r"(?i)\breach\s+(.+?)\s*[?.!]?\s*$")
_GET_TO = re.compile(r"(?i)\bget to\s+(.+?)\s*[?.!]?\s*$")
_LETS_GO = re.compile(r"(?i)\b(?:let'?s|lets)\s+go(?:\s+to)?\s+(.+?)\s*[?.!]?\s*$")
_GO_HEAD = re.compile(
    r"(?i)\b(?:go to|head to|head towards|route me(?:\s+to)?)\s+(.+?)\s*[?.!]?\s*$"
)

_STOP = frozenset(
    {
        "me",
        "here",
        "there",
        "the",
        "a",
        "an",
        "my",
        "our",
        "today",
        "tomorrow",
        "now",
    }
)

# When "X ke paas" and X is a place-type phrase, leave near empty (type filler owns X).
_NEAR_PLACE_TYPE_BLOCK = frozenset(
    {
        "petrol pump",
        "restaurant",
        "restaurants",
        "hospital",
        "hospitals",
        "atm",
        "atms",
        "metro",
        "parking",
        "cafe",
        "cafes",
        "charging stations",
    }
)


def _clean(value: str) -> str | None:
    value = value.strip().rstrip("?.!,").strip()
    value = re.sub(r"\s+", " ", value)
    if not value or value.lower() in _STOP:
        return None
    # drop trailing "near me" / "nearby" / day words on locations
    value = re.sub(r"(?i)\s+(?:near(?:\s+me)?|nearby|around me)$", "", value).strip()
    value = re.sub(r"(?i)\s+(?:ke\s+paas|paas|nazdeek)$", "", value).strip()
    # INIT-012 W3: "nazdeek hospital kahan hai" must not leave "hospital kahan hai" as near.
    value = re.sub(r"(?i)\s+kahan\s+hai$", "", value).strip()
    value = re.sub(r"(?i)\s+(?:today|tomorrow|tonight|kal|aaj)$", "", value).strip()
    if not value or value.lower() in _STOP:
        return None
    return value


def _titleish(text: str) -> str:
    """Capitalize tokens so spaCy NER can see GPEs in casual lowercase input."""
    return " ".join(part.capitalize() for part in text.split())


def _spacy_place_once(doc: object, name: str) -> str | None:
    if name in {"origin"}:
        via_prep = pobj_after_prep(doc, frozenset({"from"}))
        cleaned = _clean(via_prep) if via_prep else None
        if cleaned and cleaned.lower() != "here":
            return cleaned
        return _clean(first_place(doc) or "")
    if name in {"location", "destination", "place"}:
        via_prep = pobj_after_prep(doc, frozenset({"to", "towards", "in", "at", "for"}))
        cleaned = _clean(via_prep) if via_prep else None
        if cleaned and cleaned.lower() not in {"between", "via"}:
            return cleaned
        return _clean(first_place(doc) or "")
    return None


def _spacy_place(text: str, name: str) -> str | None:
    nlp = get_extract_nlp()
    if nlp is None:
        return None
    hit = _spacy_place_once(nlp(text), name)
    if hit:
        return hit
    # en_core_web_sm often misses all-lowercase place names — retry title-cased.
    titled = _titleish(text)
    if titled != text:
        return _spacy_place_once(nlp(titled), name)
    return None


def _regex_place(text: str, name: str) -> str | None:
    if name in {"near"}:
        if _NEAR.search(text):
            return None  # "near me" ≠ a place value
        m = _NEAR_PLACE.search(text)
        if m:
            return _clean(m.group(1))
        m = _KE_PAAS.search(text)
        if m:
            near = _clean(m.group(1))
            if near and near.lower() not in _NEAR_PLACE_TYPE_BLOCK:
                return near
        m = _PAAS_OF.search(text)
        if m:
            near = _clean(m.group(1))
            if near and near.lower() not in _NEAR_PLACE_TYPE_BLOCK:
                return near
        return None

    if name in {"location"}:
        m = _TIME_IN.search(text) or _IN_LOC_LOWER.search(text) or _IN_LOC.search(text)
        if m:
            return _clean(m.group(1))
        for m in _MEIN_LOC.finditer(text):
            loc = _clean(m.group(1))
            if loc and loc.lower() not in _MEIN_TIME_SKIP:
                return loc
        return None

    if name in {"origin"}:
        m = _FROM_PLACE.search(text)
        if m:
            origin = _clean(m.group(1))
            if origin and origin.lower() != "here":
                return origin
        return None

    # destination / place — avoid greedy "to between..." navigations
    if name in {"destination", "place"}:
        m = _KA_TRAFFIC.search(text)
        if m:
            return _clean(m.group(1))
        for pattern in (_HOW_FAR_IS, _REACH, _GET_TO, _LETS_GO, _GO_HEAD):
            m = pattern.search(text)
            if m:
                return _clean(m.group(1))
        m = _TO_PLACE.search(text)
        if m:
            dest = _clean(m.group(1))
            if dest and dest.lower() not in {"between", "via"}:
                return dest
        m = _IN_LOC_LOWER.search(text) or _MEIN_LOC.search(text) or _IN_LOC.search(text)
        if m:
            return _clean(m.group(1))
    return None


def fill_place(text: str, _arg: ArgDef, *, name: str = "") -> str | None:
    text = text.strip()
    name = name.lower()
    engine = get_extract_engine()

    if name in {"near"}:
        return _regex_place(text, name)

    if engine == "spacy":
        hit = _spacy_place(text, name)
        if hit:
            return hit
        return _regex_place(text, name)

    if engine == "hybrid":
        hit = _regex_place(text, name)
        if hit:
            return hit
        return _spacy_place(text, name)

    return _regex_place(text, name)
