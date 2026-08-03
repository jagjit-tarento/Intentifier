"""Format ArgsResult fields for TUI display (INIT-006 W4; INIT-010 W1 zero-arg)."""

from __future__ import annotations

from intentifier.args import ArgsResult
from intentifier.args.schema import IntentArgSchema


def format_args_display(
    args_result: ArgsResult,
    *,
    schema: IntentArgSchema | None = None,
) -> tuple[str, str]:
    """Return Static lines for args and missing_required.

    When ``schema`` is provided and has no arg definitions, empty fills show
    ``args: (zero-arg)``. Otherwise empty fills show ``args: (none)``.
    """
    if args_result.args:
        body = "; ".join(f"{k}={args_result.args[k]}" for k in sorted(args_result.args))
        args_line = f"args: {body}"
    elif schema is not None and not schema.args:
        args_line = "args: (zero-arg)"
    else:
        args_line = "args: (none)"
    if args_result.missing_required:
        missing_line = "missing_required: " + ";".join(args_result.missing_required)
    else:
        missing_line = "missing_required: (none)"
    return args_line, missing_line
