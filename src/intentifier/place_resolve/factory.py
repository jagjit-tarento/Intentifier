"""PlaceResolvePort factory from Settings."""

from __future__ import annotations

from intentifier.config import Settings
from intentifier.place_resolve.base import PlaceResolvePort
from intentifier.place_resolve.fake import FakePlaceResolvePort


def build_place_resolve_port(settings: Settings) -> PlaceResolvePort:
    if settings.place_resolve_port == "fake":
        return FakePlaceResolvePort()
    raise ValueError(f"Unsupported PLACE_RESOLVE_PORT: {settings.place_resolve_port!r}")
