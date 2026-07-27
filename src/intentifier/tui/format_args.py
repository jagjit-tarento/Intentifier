"""Format ArgsResult fields for TUI display (INIT-006 W4)."""

from __future__ import annotations

from intentifier.args import ArgsResult


def format_args_display(args_result: ArgsResult) -> tuple[str, str]:
    """Return Static lines for args and missing_required (``(none)`` when empty)."""
    if args_result.args:
        body = "; ".join(f"{k}={args_result.args[k]}" for k in sorted(args_result.args))
        args_line = f"args: {body}"
    else:
        args_line = "args: (none)"
    if args_result.missing_required:
        missing_line = "missing_required: " + ";".join(args_result.missing_required)
    else:
        missing_line = "missing_required: (none)"
    return args_line, missing_line
