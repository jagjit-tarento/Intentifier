"""Comparison engine factory."""

from __future__ import annotations

from intentifier.compare.base import ComparisonEngine
from intentifier.compare.cosine import CosineDistanceEngine
from intentifier.config import Settings


def build_comparison_engine(settings: Settings) -> ComparisonEngine:
    if settings.comparison_method == "cosine_distance":
        return CosineDistanceEngine()
    raise ValueError(f"Unsupported COMPARISON_METHOD={settings.comparison_method!r}")
