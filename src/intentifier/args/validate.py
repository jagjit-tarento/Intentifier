"""Post-fill arg validators (INIT-010 W4)."""

from __future__ import annotations

from intentifier.args.schema import IntentArgSchema


def apply_enum_validators(
    filled: dict[str, str],
    intent_schema: IntentArgSchema,
) -> tuple[dict[str, str], frozenset[str]]:
    """Clear enum args whose values are not in the schema ``values`` list.

    Matching is case-insensitive; surviving values are normalized to the
    canonical schema spelling. Returns ``(filled, cleared_names)``.
    """
    filled = dict(filled)
    cleared: set[str] = set()
    for name, arg_def in intent_schema.args.items():
        if arg_def.type != "enum" or name not in filled:
            continue
        raw = filled[name]
        canon = next((v for v in arg_def.values if v.casefold() == raw.casefold()), None)
        if canon is None:
            filled.pop(name, None)
            cleared.add(name)
        else:
            filled[name] = canon
    return filled, frozenset(cleared)
