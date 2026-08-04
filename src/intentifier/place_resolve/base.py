"""PlaceResolvePort protocol (INIT-012 W2)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol, runtime_checkable

STATUS_NONE = "none"
STATUS_UNIQUE = "unique"
STATUS_AMBIGUOUS = "ambiguous"


@dataclass(frozen=True)
class PlaceResolveResult:
    """Outcome of resolving one surface place string."""

    status: str  # none | unique | ambiguous
    canonical: str | None = None
    candidates: tuple[str, ...] = ()


@runtime_checkable
class PlaceResolvePort(Protocol):
    """Maps surface place/locality strings to canonical or ask candidates."""

    def resolve(self, raw: str) -> PlaceResolveResult:
        """Return none / unique+canonical / ambiguous+candidates."""
        ...
