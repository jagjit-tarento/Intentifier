"""Extract args for a known intent via schema + rules (INIT-INTENTIFIER-006 W2)."""

from __future__ import annotations

from collections.abc import Callable

from intentifier.args.rules_distance import extract_distance
from intentifier.args.rules_navigate import extract_navigate_direct
from intentifier.args.rules_reminder import extract_set_reminder
from intentifier.args.schema import (
    ArgSchemaBank,
    ArgSchemaError,
    IntentArgSchema,
    load_arg_schemas,
)
from intentifier.args.types import ArgsResult

_RULES: dict[str, Callable[[str, IntentArgSchema], dict[str, str]]] = {
    "navigate_direct": extract_navigate_direct,
    "distance": extract_distance,
    "set_reminder": extract_set_reminder,
}


def extract_args(
    text: str,
    intent_id: str,
    schema: IntentArgSchema | ArgSchemaBank | None = None,
) -> ArgsResult:
    intent_schema = _resolve_schema(intent_id, schema)
    rule = _RULES.get(intent_id)
    if rule is None:
        raise ArgSchemaError(f"No extract rules for intent {intent_id!r}")

    filled = dict(rule(text, intent_schema))

    # Never keep omit args
    for name, arg_def in intent_schema.args.items():
        if arg_def.omit:
            filled.pop(name, None)

    missing_set: set[str] = set()

    # XOR groups first
    for group in intent_schema.xor_groups:
        present = [name for name in group if name in filled and filled[name]]
        if len(present) != 1:
            for name in group:
                filled.pop(name, None)
            missing_set.update(group)

    # Other required args
    xor_members = {n for g in intent_schema.xor_groups for n in g}
    for name, arg_def in intent_schema.args.items():
        if arg_def.omit:
            continue
        if name in xor_members:
            continue
        if arg_def.required and not filled.get(name):
            filled.pop(name, None)
            missing_set.add(name)

    # Emit missing in schema arg declaration order
    missing = tuple(name for name in intent_schema.args if name in missing_set)

    # Drop empty values
    filled = {k: v for k, v in filled.items() if v}

    return ArgsResult(
        intent_id=intent_id,
        cara_action=intent_schema.cara_action,
        args=filled,
        missing_required=missing,
        unused_spans=(),
    )


def _resolve_schema(
    intent_id: str,
    schema: IntentArgSchema | ArgSchemaBank | None,
) -> IntentArgSchema:
    if schema is None:
        return load_arg_schemas().for_intent(intent_id)
    if isinstance(schema, ArgSchemaBank):
        return schema.for_intent(intent_id)
    if schema.intent_id != intent_id:
        raise ArgSchemaError(f"Schema intent_id {schema.intent_id!r} does not match {intent_id!r}")
    return schema
