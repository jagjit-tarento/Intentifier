"""Comparison engines."""

from intentifier.compare.base import ComparisonEngine
from intentifier.compare.cosine import CosineDistanceEngine
from intentifier.compare.factory import build_comparison_engine

__all__ = [
    "ComparisonEngine",
    "CosineDistanceEngine",
    "build_comparison_engine",
]
