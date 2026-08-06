"""Text-type filler (query, contact, place_type, flight, music slots, etc.)."""

from __future__ import annotations

import re

from intentifier.args.engine_ctx import get_extract_engine, get_extract_nlp
from intentifier.args.schema import ArgDef
from intentifier.args.spacy_fill import first_person

_CALL = re.compile(
    r"(?i)^(?:please\s+)?"
    r"(?:make\s+(?:a\s+)?(?:phone\s+)?call\s+to|call\s+on\s+the\s+number|call|dial|phone)\s+"
    r"(.+?)\s*[?.!]?\s*$"
)
_KO_CALL = re.compile(
    r"(?i)^(?:please\s+)?(.+?)\s+ko\s+(?:call|phone)\s+(?:karo|lagao|kar\s*do)\s*[?.!]?\s*$"
)
_KE_PAAS_QUERY = re.compile(
    r"(?i)\bke\s+paas\s+(restaurants?|hotels?|cafes?|petrol(?:\s+pump)?|atms?)\b"
)
_DIKHAO_QUERY = re.compile(r"(?i)\b(restaurants?|hotels?|cafes?)\s+dikhao\b")
_FIND_NEAR = re.compile(
    r"(?i)^(?:find|show(?:\s+me)?|which is the nearest|where's|where is)\s+(.+?)"
    r"(?:\s+near(?:\s+me)?|\s+nearby|\s+around me)?\s*[?.!]?\s*$"
)
# INIT-012 W3: bare "X kahan hai" → query (not type "nazdeek hospital kahan hai").
_KAHAN_HAI_QUERY = re.compile(r"(?i)^(.+?)\s+kahan\s+hai\s*[?.!]?\s*$")
_KAHAN_TYPE_SKIP = frozenset(
    {
        "hospital",
        "hospitals",
        "petrol",
        "petrol pump",
        "restaurant",
        "restaurants",
        "atm",
        "atms",
        "metro",
        "parking",
        "cafe",
        "cafes",
        "charging stations",
        "ev charging stations",
    }
)
_SUGGEST_TYPE = re.compile(
    r"(?i)^(?:please\s+)?(?:suggest|find|show(?:\s+me)?)\s+(?:some\s+|good\s+|nearby\s+)*"
    r"(.+?)(?:\s+around me|\s+near(?:\s+me)?|\s+nearby)?\s*[?.!]?\s*$"
)
_PLAY = re.compile(
    r"(?i)^(?:hey\b[\w\s,]*?)?(?:can you (?:please )?|please |we(?:'ll| will)\s+)?"
    r"(?:play|suggest|fire up)\s+(.+?)\s*[?.!]?\s*$"
)
# INIT-011: Latin Hinglish music — anchored so bare "chalao" does not steal non-music.
_GAANA_CHALAO = re.compile(r"(?i)^(?:please\s+)?gaana\s+chalao\s+(.+?)\s*[?.!]?\s*$")
_PLATFORM_PE_CHALAO = re.compile(
    r"(?i)^(?:please\s+)?(spotify|youtube(?:\s+music)?|apple\s+music)\s+pe\s+"
    r"(.+?)\s+chalao\s*[?.!]?\s*$"
)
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
_BY_ARTIST = re.compile(
    r"(?i)\b(?:by|from)\s+(.+?)(?:\s+on\s+(?:spotify|youtube(?:\s+music)?|apple\s+music)|"
    r"\s*[?.!]?\s*$)"
)
_PLATFORM_ON = re.compile(r"(?i)\bon\s+(spotify|youtube\s+music|youtube|apple\s+music)\b")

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

# Longer aliases first so "youtube music" wins over "youtube".
_PLATFORM_ALIASES: tuple[tuple[str, str], ...] = (
    ("youtube music", "youtube music"),
    ("apple music", "apple music"),
    ("spotify", "spotify"),
    ("youtube", "youtube"),
)

_VAGUE_PLAY = re.compile(r"(?i)^(some|any)\b|^(a|the)\s+songs?\b|^songs?\b|^music\b|^something\b")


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


def _normalize_platform(raw: str) -> str:
    lower = raw.strip().lower()
    for alias, canon in _PLATFORM_ALIASES:
        if lower == alias or alias in lower:
            return canon
    return lower


def _play_rest(text: str) -> str | None:
    m = _PLAY.match(text.strip())
    if not m:
        return None
    return m.group(1).strip()


def _strip_music_suffixes(rest: str) -> str:
    rest = _PLATFORM_ON.sub("", rest)
    rest = re.sub(r"(?i)\s+(?:by|from)\s+.+$", "", rest)
    return rest.strip()


def _music_track(text: str) -> str | None:
    """Return a concrete track title, or None for vague play requests."""
    stripped = text.strip()
    m = _GAANA_CHALAO.match(stripped)
    if m:
        cleaned = _clean(m.group(1))
        if cleaned is None:
            return None
        if re.fullmatch(r"(?i)songs?", cleaned):
            return None
        return cleaned
    m = _PLATFORM_PE_CHALAO.match(stripped)
    if m:
        cleaned = _clean(m.group(2))
        if cleaned is None:
            return None
        if re.fullmatch(r"(?i)songs?", cleaned):
            return None
        return cleaned
    rest = _play_rest(text)
    if rest is None:
        return None
    if rest.lower().startswith("my favorite"):
        return None
    if _VAGUE_PLAY.search(rest):
        return None
    title = _strip_music_suffixes(rest)
    cleaned = _clean(title)
    if cleaned is None:
        return None
    # Bare "song" / "songs" after stripping articles is vague, not a title.
    if re.fullmatch(r"(?i)songs?", cleaned):
        return None
    return cleaned


def _music_artist(text: str) -> str | None:
    m = _BY_ARTIST.search(text)
    if not m:
        return None
    return _clean(m.group(1))


def _music_platform(text: str) -> str | None:
    m = _PLATFORM_PE_CHALAO.match(text.strip())
    if m:
        return _normalize_platform(m.group(1))
    m = _PLATFORM_ON.search(text)
    if m:
        return _normalize_platform(m.group(1))
    lower = text.lower()
    for alias, canon in _PLATFORM_ALIASES:
        if alias in lower:
            return canon
    return None


def fill_text(text: str, arg: ArgDef, *, name: str = "") -> str | None:
    text = text.strip()
    name = (name or arg.name).lower()

    if name == "contact":
        engine = get_extract_engine()

        def _regex_contact() -> str | None:
            m = _KO_CALL.match(text)
            if m:
                return _clean(m.group(1))
            m = _CALL.match(text)
            if m:
                return _clean(m.group(1))
            return None

        def _spacy_contact() -> str | None:
            nlp = get_extract_nlp()
            if nlp is None:
                return None
            person = first_person(nlp(text))
            if person:
                return _clean(person)
            # Title-case retry — sm model often misses lowercase PERSON.
            titled = " ".join(p.capitalize() for p in text.split())
            if titled != text:
                person = first_person(nlp(titled))
                if person:
                    return _clean(person)
            return None

        if engine == "spacy":
            hit = _spacy_contact()
            if hit:
                return hit
            return _regex_contact()
        if engine == "hybrid":
            hit = _regex_contact()
            if hit:
                return hit
            return _spacy_contact()
        return _regex_contact()

    if name == "place_type":
        lower = text.lower()
        for pt in _PLACE_TYPES:
            if pt in lower:
                return pt
        m = _ON_ROUTE.search(text) or _SUGGEST_TYPE.match(text)
        if m:
            return _clean(m.group(1))
        return None

    if name == "track":
        return _music_track(text)

    if name == "artist":
        return _music_artist(text)

    if name == "platform":
        return _music_platform(text)

    if name == "query":
        # XOR exclusivity: never emit query when a structured track is available.
        if _music_track(text) is not None:
            return None
        m = _KE_PAAS_QUERY.search(text) or _DIKHAO_QUERY.search(text)
        if m:
            return _clean(m.group(1))
        m = _FIND_NEAR.match(text)
        if m:
            return _clean(m.group(1))
        m = _KAHAN_HAI_QUERY.match(text)
        if m:
            raw = _clean(m.group(1))
            if raw:
                lower = raw.lower()
                # Type / nazdeek probes belong to place_type, not query.
                if lower.startswith(("nazdeek ", "paas ", "paas mein ")):
                    return None
                if lower in _KAHAN_TYPE_SKIP or any(
                    lower == pt or lower.endswith(" " + pt) for pt in _KAHAN_TYPE_SKIP
                ):
                    return None
                return raw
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
