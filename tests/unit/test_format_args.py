"""Unit tests for TUI args display formatting."""

from __future__ import annotations

from intentifier.args import ArgsResult
from intentifier.tui.format_args import format_args_display


def test_format_args_display_filled() -> None:
    result = ArgsResult(
        intent_id="distance",
        cara_action="navigation.distance",
        args={"destination": "Mysore", "mode": "drive"},
        missing_required=(),
    )
    args_line, missing_line = format_args_display(result)
    assert args_line == "args: destination=Mysore; mode=drive"
    assert missing_line == "missing_required: (none)"


def test_format_args_display_missing() -> None:
    result = ArgsResult(
        intent_id="set_reminder",
        cara_action="reminders.set",
        args={"task": "call mom"},
        missing_required=("delay", "time"),
    )
    args_line, missing_line = format_args_display(result)
    assert args_line == "args: task=call mom"
    assert missing_line == "missing_required: delay;time"


def test_format_args_display_empty() -> None:
    result = ArgsResult(
        intent_id="music_play",
        cara_action="",
        args={},
        missing_required=(),
    )
    args_line, missing_line = format_args_display(result)
    assert args_line == "args: (none)"
    assert missing_line == "missing_required: (none)"
