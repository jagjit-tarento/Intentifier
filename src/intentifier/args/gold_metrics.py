"""Extract gold comparison helpers (INIT-010 W1)."""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from intentifier.args.types import ArgsResult


def is_exact(
    result: ArgsResult,
    gold_args: Mapping[str, str],
    gold_missing: Sequence[str] | frozenset[str],
) -> bool:
    """True when filled args and missing_required match gold."""
    return dict(result.args) == dict(gold_args) and frozenset(result.missing_required) == frozenset(
        gold_missing
    )


def is_false_complete(
    result: ArgsResult,
    gold_args: Mapping[str, str],
    gold_missing: Sequence[str] | frozenset[str],
) -> bool:
    """Wrong fill on a gold-complete row with non-empty expected args.

    Denominator row: gold ``missing_required`` empty and gold ``args`` non-empty.
    False-complete: pred missing_required empty, every gold key present, ≥1 value ≠ gold.
    """
    if gold_missing or not gold_args:
        return False
    if result.missing_required:
        return False
    if any(key not in result.args for key in gold_args):
        return False
    return any(result.args[key] != value for key, value in gold_args.items())
