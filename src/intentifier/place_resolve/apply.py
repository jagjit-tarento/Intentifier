"""Apply PlaceResolve to filled place-like args (INIT-012 W2)."""

from __future__ import annotations

from intentifier.place_resolve.base import (
    STATUS_AMBIGUOUS,
    STATUS_UNIQUE,
    PlaceResolvePort,
)
from intentifier.place_resolve.fake import FakePlaceResolvePort

# Same place-like names as gazetteer_in (query = whole-value match only).
PLACE_LIKE_ARGS = frozenset(
    {
        "destination",
        "origin",
        "location",
        "place",
        "near",
        "query",
    }
)

_default_port: PlaceResolvePort | None = None


def default_place_resolve_port() -> PlaceResolvePort:
    global _default_port
    if _default_port is None:
        _default_port = FakePlaceResolvePort()
    return _default_port


def apply_place_resolve(
    filled: dict[str, str],
    port: PlaceResolvePort | None = None,
) -> tuple[dict[str, str], tuple[str, ...]]:
    """Resolve place-like args.

    Returns ``(new_filled, ask_candidates)``.
    Unique → canonical; ambiguous → arg removed + candidates accumulated;
    none → leave value.
    """
    resolver = port if port is not None else default_place_resolve_port()
    out = dict(filled)
    candidates: list[str] = []
    for name in list(out.keys()):
        if name.lower() not in PLACE_LIKE_ARGS:
            continue
        value = out[name]
        if not value or not value.strip():
            continue
        result = resolver.resolve(value)
        if result.status == STATUS_UNIQUE and result.canonical:
            out[name] = result.canonical
        elif result.status == STATUS_AMBIGUOUS and result.candidates:
            out.pop(name, None)
            for label in result.candidates:
                if label not in candidates:
                    candidates.append(label)
    return out, tuple(candidates)
