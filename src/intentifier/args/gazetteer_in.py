"""IN honorific strip + place alias delegate (INIT-011 W2; INIT-012 W2).

City aliases live in ``place_resolve.aliases`` (absorbed INIT-012 W2).
Honorific strip remains here. Order in extract finalize: honorific → PlaceResolve.
"""

from __future__ import annotations

import re

from intentifier.place_resolve.aliases import PLACE_ALIASES_UNIQUE

_HONORIFIC_TRAIL = re.compile(r"(?i)\s+\b(?:ji|sir|madam)\s*$")

# Place / contact-like arg names that receive alias + honorific normalize.
_PLACE_LIKE = frozenset(
    {
        "destination",
        "origin",
        "location",
        "place",
        "near",
        "query",  # may hold place-ish spans; alias only if whole value matches
    }
)
_CONTACT_LIKE = frozenset({"contact"})

_UNIQUE_MAP = {alias: canon for alias, canon in PLACE_ALIASES_UNIQUE}


def normalize_place_alias(value: str) -> str:
    """Map known unique city/locality aliases to canonical; leave others unchanged.

    Ambiguous names are **not** resolved here — PlaceResolve handles N-match ask.
    """
    raw = value.strip()
    if not raw:
        return raw
    key = " ".join(raw.lower().split())
    return _UNIQUE_MAP.get(key, raw)


def strip_honorific(value: str) -> str:
    """Strip trailing ji/sir/madam; phones / empty untouched."""
    raw = value.strip()
    if not raw:
        return raw
    # Digits / +91 — opaque
    if re.search(r"\d", raw) or raw.startswith("+"):
        return raw
    return _HONORIFIC_TRAIL.sub("", raw).strip() or raw


def normalize_arg_value(name: str, value: str) -> str:
    """Normalize one filled arg by name (honorific + unique alias only)."""
    name = (name or "").lower()
    out = value.strip()
    if not out:
        return out
    if name in _CONTACT_LIKE:
        out = strip_honorific(out)
        return out
    if name in _PLACE_LIKE:
        out = strip_honorific(out)
        out = normalize_place_alias(out)
        return out
    # Other args: still strip honorific if trailing (harmless for most)
    return out


def normalize_filled_args(filled: dict[str, str]) -> dict[str, str]:
    """Return a new dict with honorific + unique alias normalize applied."""
    return {k: normalize_arg_value(k, v) for k, v in filled.items() if v}
