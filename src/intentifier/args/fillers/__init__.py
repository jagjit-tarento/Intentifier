"""Shared type-based arg fillers (INIT-008 W3)."""

from __future__ import annotations

from intentifier.args.fillers.clock import fill_clock_or_datetime
from intentifier.args.fillers.number import fill_number
from intentifier.args.fillers.place import fill_place
from intentifier.args.fillers.text import fill_text
from intentifier.args.schema import ArgDef, IntentArgSchema

_FILLERS = {
    "place": fill_place,
    "number": fill_number,
    "text": fill_text,
    "clock_or_datetime": fill_clock_or_datetime,
}


def fill_by_schema(text: str, schema: IntentArgSchema) -> dict[str, str]:
    """Fill non-omit args using type fillers; skip types without a filler."""
    filled: dict[str, str] = {}
    for name, arg_def in schema.args.items():
        if arg_def.omit:
            continue
        filler = _FILLERS.get(arg_def.type)
        if filler is None:
            continue
        value = filler(text, arg_def, name=name)
        if value:
            filled[name] = value
    return filled


__all__ = ["fill_by_schema", "ArgDef"]
