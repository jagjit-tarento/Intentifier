"""Tiny IN place alias + honorific normalize (INIT-011 W2).

Canonical city forms align with EN `args_gold.tsv` (e.g. Bangalore, not Bengaluru)
so normalize does not regress English exact-match CI.
"""

from __future__ import annotations

import re

# Longer aliases first where needed. Match is case-insensitive on full value.
_PLACE_ALIASES: tuple[tuple[str, str], ...] = (
    ("bengaluru", "Bangalore"),
    ("bangalore", "Bangalore"),
    ("bombay", "Mumbai"),
    ("mumbai", "Mumbai"),
    ("madras", "Chennai"),
    ("chennai", "Chennai"),
    ("mysuru", "Mysore"),
    ("mysore", "Mysore"),
    ("calcutta", "Kolkata"),
    ("kolkata", "Kolkata"),
    ("gurugram", "Gurugram"),
    ("gurgaon", "Gurugram"),
)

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


def normalize_place_alias(value: str) -> str:
    """Map known city aliases to canonical; leave localities unchanged."""
    raw = value.strip()
    if not raw:
        return raw
    key = raw.lower()
    for alias, canon in _PLACE_ALIASES:
        if key == alias:
            return canon
    return raw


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
    """Normalize one filled arg by name."""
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
    """Return a new dict with IN gazetteer normalize applied."""
    return {k: normalize_arg_value(k, v) for k, v in filled.items() if v}
