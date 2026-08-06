"""In-repo FakePlaceResolvePort (INIT-012 W2)."""

from __future__ import annotations

from dataclasses import dataclass, field

from intentifier.place_resolve.aliases import PLACE_ALIASES_AMBIGUOUS, PLACE_ALIASES_UNIQUE
from intentifier.place_resolve.base import (
    STATUS_AMBIGUOUS,
    STATUS_NONE,
    STATUS_UNIQUE,
    PlaceResolveResult,
)


def _unique_map() -> dict[str, str]:
    return {alias: canon for alias, canon in PLACE_ALIASES_UNIQUE}


@dataclass
class FakePlaceResolvePort:
    """Local alias table: 0 leave / 1 canon / N city-qualified candidates."""

    calls: list[str] = field(default_factory=list)
    _unique: dict[str, str] = field(default_factory=_unique_map)
    _ambiguous: dict[str, tuple[str, ...]] = field(
        default_factory=lambda: dict(PLACE_ALIASES_AMBIGUOUS)
    )

    def resolve(self, raw: str) -> PlaceResolveResult:
        text = (raw or "").strip()
        self.calls.append(text)
        if not text:
            return PlaceResolveResult(status=STATUS_NONE)
        key = " ".join(text.lower().split())
        amb = self._ambiguous.get(key)
        if amb is not None:
            return PlaceResolveResult(status=STATUS_AMBIGUOUS, candidates=amb)
        canon = self._unique.get(key)
        if canon is not None:
            return PlaceResolveResult(status=STATUS_UNIQUE, canonical=canon)
        return PlaceResolveResult(status=STATUS_NONE)

    @property
    def call_count(self) -> int:
        return len(self.calls)

    @property
    def alias_count(self) -> int:
        return len(self._unique)
