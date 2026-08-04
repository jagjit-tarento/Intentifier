"""Merge schema-constrained repair fills into ArgsResult (INIT-008 W5)."""

from __future__ import annotations

from intentifier.args.extract import _apply_schema_constraints, _resolve_schema
from intentifier.args.types import ArgsResult
from intentifier.args.validate import apply_enum_validators
from intentifier.llm.types import RepairDecision
from intentifier.response import format_ask_message


def apply_repair_fills(
    args_result: ArgsResult,
    fills: dict[str, str],
    *,
    intent_id: str | None = None,
) -> RepairDecision:
    """Keep only keys listed in ``missing_required``; re-apply schema constraints."""
    intent = intent_id or args_result.intent_id
    missing = set(args_result.missing_required)
    allowed = {k: str(v).strip() for k, v in fills.items() if k in missing and str(v).strip()}
    merged = dict(args_result.args)
    merged.update(allowed)
    schema = _resolve_schema(intent, None)
    filled, still_missing = _apply_schema_constraints(merged, schema)
    filled, cleared = apply_enum_validators(filled, schema)
    if cleared:
        filled, still_missing = _apply_schema_constraints(filled, schema)
    updated = ArgsResult(
        intent_id=args_result.intent_id,
        cara_action=args_result.cara_action,
        args=filled,
        missing_required=still_missing,
        unused_spans=args_result.unused_spans,
        rule_strength=args_result.rule_strength,
        place_candidates=args_result.place_candidates if still_missing else (),
    )
    if still_missing:
        return RepairDecision(
            args_result=updated,
            ready=False,
            ask_message=format_ask_message(
                still_missing,
                updated.place_candidates,
            ),
        )
    return RepairDecision(args_result=updated, ready=True, ask_message=None)
