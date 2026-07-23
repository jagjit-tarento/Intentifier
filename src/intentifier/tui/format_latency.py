"""Format wall-clock latency milliseconds for TUI display (INIT-004)."""

from __future__ import annotations


def format_latency_ms(ms: float) -> str:
    """Format ms for TUI: 1 fractional digit, or 3 when ``ms < 0.1``."""
    if ms < 0.1:
        return f"{ms:.3f} ms"
    return f"{ms:.1f} ms"
