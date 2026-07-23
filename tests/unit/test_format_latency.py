"""Unit tests for TUI latency formatting (INIT-004 W3)."""

from __future__ import annotations

from intentifier.tui.format_latency import format_latency_ms


def test_format_latency_ms_one_fractional_digit() -> None:
    assert format_latency_ms(12.3) == "12.3 ms"
    assert format_latency_ms(0.1) == "0.1 ms"
    assert format_latency_ms(1.0) == "1.0 ms"


def test_format_latency_ms_three_digits_when_under_tenth() -> None:
    assert format_latency_ms(0.045) == "0.045 ms"
    assert format_latency_ms(0.0) == "0.000 ms"
    assert format_latency_ms(0.099) == "0.099 ms"
