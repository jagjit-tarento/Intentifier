"""Extract args for a known intent via schema + rules (INIT-007 W2)."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from intentifier.args.default_extract import default_fill
from intentifier.args.engine_ctx import extract_context, get_extract_engine
from intentifier.args.fillers import fill_by_schema
from intentifier.args.gazetteer_in import normalize_filled_args
from intentifier.args.rules_distance import extract_distance
from intentifier.args.rules_navigate import extract_navigate_direct
from intentifier.args.rules_reminder import extract_set_reminder
from intentifier.args.schema import (
    ArgSchemaBank,
    ArgSchemaError,
    IntentArgSchema,
    load_arg_schemas,
)
from intentifier.args.spacy_nlp import SpacyUnavailableError, get_spacy_nlp
from intentifier.args.types import ArgsResult
from intentifier.args.validate import apply_enum_validators
from intentifier.config import Settings
from intentifier.place_resolve import apply_place_resolve, default_place_resolve_port
from intentifier.place_resolve.base import PlaceResolvePort

_RULES: dict[str, Callable[[str, IntentArgSchema], dict[str, str]]] = {
    "navigate_direct": extract_navigate_direct,
    "distance": extract_distance,
    "set_reminder": extract_set_reminder,
}

# spaCy / hybrid type fillers may recover these when strong-rule regex misses.
_ENGINE_FILLABLE_TYPES = frozenset({"place", "clock_or_datetime"})
_ENGINE_FILLABLE_TEXT_NAMES = frozenset({"contact"})

STRENGTH_ZERO_ARG = 1.0
STRENGTH_STRONG_COMPLETE = 0.9
STRENGTH_STRONG_INCOMPLETE = 0.5
STRENGTH_DEFAULT_WEAK = 0.3


def extract_args(
    text: str,
    intent_id: str,
    schema: IntentArgSchema | ArgSchemaBank | None = None,
    *,
    extract_engine: str | None = None,
    nlp: Any | None = None,
    settings: Settings | None = None,
) -> ArgsResult:
    engine, resolved_nlp = _resolve_engine(extract_engine, nlp, settings)
    with extract_context(engine=engine, nlp=resolved_nlp):
        return _extract_args_inner(text, intent_id, schema)


def _resolve_engine(
    extract_engine: str | None,
    nlp: Any | None,
    settings: Settings | None,
) -> tuple[str, Any | None]:
    if extract_engine is None:
        try:
            active = settings if settings is not None else Settings.load()
            engine = active.extract_engine
        except Exception:
            engine = "regex"
    else:
        engine = extract_engine

    if engine == "regex":
        return "regex", None

    if engine not in {"hybrid", "spacy"}:
        return "regex", None

    if nlp is not None:
        return engine, nlp
    try:
        return engine, get_spacy_nlp()
    except SpacyUnavailableError:
        # Soft fallback: behave as regex so probes still work without the model.
        return "regex", None


def _finalize_filled(
    filled: dict[str, str],
    intent_schema: IntentArgSchema,
    *,
    strong_rule: bool,
    place_resolve: PlaceResolvePort | None = None,
) -> tuple[dict[str, str], tuple[str, ...], float, tuple[str, ...]]:
    filled, missing = _apply_schema_constraints(filled, intent_schema)
    filled, cleared = apply_enum_validators(filled, intent_schema)
    if cleared:
        filled, missing = _apply_schema_constraints(filled, intent_schema)
    # INIT-011/012: honorific + unique alias, then PlaceResolve (1→canon; N→ask).
    filled = normalize_filled_args(filled)
    filled, place_candidates = apply_place_resolve(
        filled,
        place_resolve if place_resolve is not None else default_place_resolve_port(),
    )
    filled, missing = _apply_schema_constraints(filled, intent_schema)
    if strong_rule:
        strength = STRENGTH_STRONG_COMPLETE if not missing else STRENGTH_STRONG_INCOMPLETE
    elif not filled:
        strength = STRENGTH_DEFAULT_WEAK
    elif missing:
        strength = STRENGTH_STRONG_INCOMPLETE
    else:
        strength = STRENGTH_STRONG_COMPLETE
    return filled, missing, strength, place_candidates


def _extract_args_inner(
    text: str,
    intent_id: str,
    schema: IntentArgSchema | ArgSchemaBank | None,
) -> ArgsResult:
    intent_schema = _resolve_schema(intent_id, schema)

    # Zero-arg intents
    if not intent_schema.args:
        return ArgsResult(
            intent_id=intent_id,
            cara_action=intent_schema.cara_action,
            args={},
            missing_required=(),
            unused_spans=(),
            rule_strength=STRENGTH_ZERO_ARG,
        )

    rule = _RULES.get(intent_id)
    if rule is not None:
        filled = dict(rule(text, intent_schema))
        filled, missing, strength, place_candidates = _finalize_filled(
            filled, intent_schema, strong_rule=True
        )
        # Strong rules stay regex SSOT on hit; on miss, hybrid/spacy type fillers
        # may recover place / clock / contact (INIT-010 hybrid on-miss).
        if missing and get_extract_engine() in {"hybrid", "spacy"}:
            filled = _merge_engine_fills_for_missing(text, intent_schema, filled, missing)
            filled, missing, strength, place_candidates = _finalize_filled(
                filled, intent_schema, strong_rule=True
            )
        return ArgsResult(
            intent_id=intent_id,
            cara_action=intent_schema.cara_action,
            args=filled,
            missing_required=missing,
            unused_spans=(),
            rule_strength=strength,
            place_candidates=place_candidates,
        )

    # Type-platform path (INIT-008 W3) — never raise for known schema ids
    filled = dict(default_fill(text, intent_schema))
    filled, missing, strength, place_candidates = _finalize_filled(
        filled, intent_schema, strong_rule=False
    )
    return ArgsResult(
        intent_id=intent_id,
        cara_action=intent_schema.cara_action,
        args=filled,
        missing_required=missing,
        unused_spans=(),
        rule_strength=strength,
        place_candidates=place_candidates,
    )


def _merge_engine_fills_for_missing(
    text: str,
    intent_schema: IntentArgSchema,
    filled: dict[str, str],
    missing: tuple[str, ...],
) -> dict[str, str]:
    """Fill only missing place/clock/contact args via type fillers (hybrid/spacy)."""
    if not missing:
        return filled
    miss_set = set(missing)
    candidates = {
        name
        for name in miss_set
        if name in intent_schema.args
        and (
            intent_schema.args[name].type in _ENGINE_FILLABLE_TYPES
            or (intent_schema.args[name].type == "text" and name in _ENGINE_FILLABLE_TEXT_NAMES)
        )
    }
    if not candidates:
        return filled
    extras = fill_by_schema(text, intent_schema)
    out = dict(filled)
    for name in candidates:
        value = extras.get(name)
        if value:
            out[name] = value
    return out


def _apply_schema_constraints(
    filled: dict[str, str],
    intent_schema: IntentArgSchema,
) -> tuple[dict[str, str], tuple[str, ...]]:
    filled = dict(filled)

    for name, arg_def in intent_schema.args.items():
        if arg_def.omit:
            filled.pop(name, None)

    missing_set: set[str] = set()

    for group in intent_schema.xor_groups:
        present = [name for name in group if name in filled and filled[name]]
        if len(present) != 1:
            for name in group:
                filled.pop(name, None)
            missing_set.update(group)

    xor_members = {n for g in intent_schema.xor_groups for n in g}
    for name, arg_def in intent_schema.args.items():
        if arg_def.omit:
            continue
        if name in xor_members:
            continue
        if arg_def.required and not filled.get(name):
            filled.pop(name, None)
            missing_set.add(name)

    missing = tuple(name for name in intent_schema.args if name in missing_set)
    filled = {k: v for k, v in filled.items() if v}
    return filled, missing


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
