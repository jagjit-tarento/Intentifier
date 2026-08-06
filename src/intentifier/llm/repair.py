"""Schema-constrained LLM repair (INIT-008 slot fill; INIT-012 W5 structured)."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

from intentifier.args.extract import _apply_schema_constraints, _resolve_schema
from intentifier.args.gazetteer_in import normalize_filled_args
from intentifier.args.schema import ArgSchemaError
from intentifier.args.types import ArgsResult
from intentifier.args.validate import apply_enum_validators
from intentifier.classify import Prediction
from intentifier.data.intents import IntentBank, IntentDataError
from intentifier.llm.types import RepairDecision
from intentifier.place_resolve import apply_place_resolve, default_place_resolve_port
from intentifier.response import format_ask_message

# Default strength for LLM-filled args (not strong-rule regex).
_LLM_RULE_STRENGTH = 0.5


def apply_repair_fills(
    args_result: ArgsResult,
    fills: dict[str, str],
    *,
    intent_id: str | None = None,
) -> RepairDecision:
    """Keep only keys listed in ``missing_required``; re-apply schema constraints.

    INIT-008 path (args-only fill for current intent). Prefer
    :func:`validate_structured_repair` for INIT-012 ``{intent, args}``.
    """
    intent = intent_id or args_result.intent_id
    missing = set(args_result.missing_required)
    allowed = {k: str(v).strip() for k, v in fills.items() if k in missing and str(v).strip()}
    merged = dict(args_result.args)
    merged.update(allowed)
    return validate_structured_repair(intent_id=intent, args=merged)


def validate_structured_repair(
    *,
    intent_id: str,
    args: dict[str, str],
) -> RepairDecision:
    """Validate bank leaf intent + args schema; PlaceResolve; return ready or ask."""
    intent = str(intent_id).strip()
    if not intent:
        return RepairDecision(
            args_result=ArgsResult(
                intent_id="",
                cara_action="",
                args={},
                missing_required=("intent",),
                rule_strength=_LLM_RULE_STRENGTH,
            ),
            ready=False,
            ask_message=format_ask_message(("intent",)),
        )

    try:
        schema = _resolve_schema(intent, None)
    except ArgSchemaError:
        return RepairDecision(
            args_result=ArgsResult(
                intent_id=intent,
                cara_action="",
                args={},
                missing_required=("intent",),
                rule_strength=_LLM_RULE_STRENGTH,
            ),
            ready=False,
            ask_message=format_ask_message(("intent",)),
        )

    allowed_names = set(schema.args)
    cleaned = {k: str(v).strip() for k, v in args.items() if k in allowed_names and str(v).strip()}

    filled, missing = _apply_schema_constraints(cleaned, schema)
    filled, cleared = apply_enum_validators(filled, schema)
    if cleared:
        filled, missing = _apply_schema_constraints(filled, schema)
    filled = normalize_filled_args(filled)
    filled, place_candidates = apply_place_resolve(filled, default_place_resolve_port())
    filled, missing = _apply_schema_constraints(filled, schema)

    updated = ArgsResult(
        intent_id=schema.intent_id,
        cara_action=schema.cara_action,
        args=filled,
        missing_required=missing,
        unused_spans=(),
        rule_strength=_LLM_RULE_STRENGTH,
        place_candidates=place_candidates if (missing or place_candidates) else (),
    )
    if missing or place_candidates:
        ask_missing = (
            missing
            if missing
            else tuple(sorted(set(schema.args) & {"query", "destination"})) or ("query",)
        )
        return RepairDecision(
            args_result=updated,
            ready=False,
            ask_message=format_ask_message(ask_missing, updated.place_candidates),
        )
    return RepairDecision(args_result=updated, ready=True, ask_message=None)


def prediction_after_repair(prediction: Prediction, intent_id: str) -> Prediction:
    """Update intent (+ capability when bank loads) after structured repair."""
    capability_id = prediction.capability_id
    try:
        bank = IntentBank.load(Path("data/intents.yaml"))
        capability_id = bank.capability_of(intent_id)
    except (IntentDataError, KeyError, ValueError, FileNotFoundError, OSError, TypeError):
        pass
    return replace(prediction, intent_id=intent_id, capability_id=capability_id)
