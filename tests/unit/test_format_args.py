"""Unit tests for TUI args display formatting."""

from __future__ import annotations

from intentifier.args import ArgsResult, IntentArgSchema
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


def test_format_args_display_empty_without_schema() -> None:
    result = ArgsResult(
        intent_id="music_play",
        cara_action="media.play",
        args={},
        missing_required=("query",),
    )
    args_line, missing_line = format_args_display(result)
    assert args_line == "args: (none)"
    assert missing_line == "missing_required: query"


def test_format_args_display_zero_arg() -> None:
    schema = IntentArgSchema(
        intent_id="pause_media",
        cara_action="media.pause",
        args={},
    )
    result = ArgsResult(
        intent_id="pause_media",
        cara_action="media.pause",
        args={},
        missing_required=(),
    )
    args_line, missing_line = format_args_display(result, schema=schema)
    assert args_line == "args: (zero-arg)"
    assert missing_line == "missing_required: (none)"


def test_format_args_display_optional_unfilled() -> None:
    from intentifier.args.schema import ArgDef

    schema = IntentArgSchema(
        intent_id="current_weather",
        cara_action="weather.current",
        args={
            "location": ArgDef(name="location", type="place", required=False),
        },
    )
    result = ArgsResult(
        intent_id="current_weather",
        cara_action="weather.current",
        args={},
        missing_required=(),
    )
    args_line, missing_line = format_args_display(result, schema=schema)
    assert args_line == "args: (none)"
    assert missing_line == "missing_required: (none)"
