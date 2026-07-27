"""Arg schema SSOT loading and validation (INIT-007 W1 full-bank)."""

from __future__ import annotations

import re
from collections.abc import Collection
from dataclasses import dataclass
from pathlib import Path

import yaml

from intentifier.data.intents import IntentBank

ID_RE = re.compile(r"^[a-z][a-z0-9_]*$")
ARG_NAME_RE = ID_RE

DEFAULT_ARG_SCHEMAS_PATH = Path("data/arg_schemas.yaml")
DEFAULT_INTENTS_PATH = Path("data/intents.yaml")
# Pipeline extract gating (INIT-006 slice) — keep through INIT-007 W1.
SLICE_INTENT_IDS = frozenset({"navigate_direct", "distance", "set_reminder"})
ALLOWED_ARG_TYPES = frozenset({"place", "text", "enum", "clock_or_datetime", "duration", "number"})


class ArgSchemaError(ValueError):
    """Invalid arg schemas file."""


@dataclass(frozen=True)
class ArgDef:
    name: str
    type: str
    required: bool
    omit: bool = False
    values: tuple[str, ...] = ()


@dataclass(frozen=True)
class IntentArgSchema:
    intent_id: str
    cara_action: str
    args: dict[str, ArgDef]
    xor_groups: tuple[tuple[str, ...], ...] = ()


@dataclass(frozen=True)
class ArgSchemaBank:
    version: int
    intents: dict[str, IntentArgSchema]
    source_path: Path

    def for_intent(self, intent_id: str) -> IntentArgSchema:
        schema = self.intents.get(intent_id)
        if schema is None:
            raise ArgSchemaError(f"No arg schema for intent {intent_id!r}")
        return schema


def assert_arg_schema_parity(
    schema_ids: Collection[str],
    intent_ids: Collection[str],
) -> None:
    """Raise if schema intent keys are not exactly the intent bank leaf set."""
    schema_set = {str(x) for x in schema_ids}
    intent_set = {str(x) for x in intent_ids}
    if schema_set == intent_set:
        return
    missing = sorted(intent_set - schema_set)
    extra = sorted(schema_set - intent_set)
    parts: list[str] = []
    if missing:
        parts.append(f"missing={missing}")
    if extra:
        parts.append(f"extra={extra}")
    raise ArgSchemaError(
        "arg schema intent ids must exactly match intent bank; " + "; ".join(parts)
    )


def load_arg_schemas(
    path: Path | None = None,
    *,
    intents_path: Path | None = None,
    intent_ids: Collection[str] | None = None,
) -> ArgSchemaBank:
    """Load and validate arg schemas.

    Bank parity: schema intent keys must equal ``intent_ids`` when provided,
    otherwise the leaf ids from ``IntentBank`` at ``intents_path`` (default
    ``data/intents.yaml``).
    """
    path = Path(path) if path is not None else DEFAULT_ARG_SCHEMAS_PATH
    if not path.is_file():
        raise ArgSchemaError(f"Arg schemas file not found: {path}")

    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise ArgSchemaError(f"Invalid YAML in {path}: {exc}") from exc

    if not isinstance(raw, dict):
        raise ArgSchemaError(f"Arg schemas root must be a mapping in {path}")

    version = raw.get("version")
    if version != 1:
        raise ArgSchemaError(f"Unsupported arg schemas version={version!r}; expected 1")

    intents_raw = raw.get("intents")
    if not isinstance(intents_raw, dict) or not intents_raw:
        raise ArgSchemaError("intents must be a non-empty mapping")

    keys = {str(k) for k in intents_raw}
    if intent_ids is not None:
        expected = {str(x) for x in intent_ids}
    else:
        bank_path = Path(intents_path) if intents_path is not None else DEFAULT_INTENTS_PATH
        if not bank_path.is_file():
            raise ArgSchemaError(f"Intents file not found for parity: {bank_path}")
        expected = set(IntentBank.load(bank_path).intent_ids)
    assert_arg_schema_parity(keys, expected)

    intents: dict[str, IntentArgSchema] = {}
    for intent_id, body in intents_raw.items():
        intent_id = str(intent_id)
        if not ID_RE.match(intent_id):
            raise ArgSchemaError(f"Invalid intent id {intent_id!r}; expected [a-z][a-z0-9_]*")
        if not isinstance(body, dict):
            raise ArgSchemaError(f"Intent {intent_id!r} body must be a mapping")

        cara_action = body.get("cara_action")
        if not isinstance(cara_action, str) or not cara_action.strip():
            raise ArgSchemaError(f"Intent {intent_id!r} needs a non-empty cara_action")

        args_raw = body.get("args")
        if args_raw is None:
            args_raw = {}
        if not isinstance(args_raw, dict):
            raise ArgSchemaError(f"Intent {intent_id!r} args must be a mapping")

        args: dict[str, ArgDef] = {}
        for arg_name, arg_body in args_raw.items():
            arg_name = str(arg_name)
            if not ARG_NAME_RE.match(arg_name):
                raise ArgSchemaError(f"Intent {intent_id!r} has invalid arg name {arg_name!r}")
            if not isinstance(arg_body, dict):
                raise ArgSchemaError(
                    f"Intent {intent_id!r} arg {arg_name!r} body must be a mapping"
                )

            arg_type = arg_body.get("type")
            if arg_type not in ALLOWED_ARG_TYPES:
                raise ArgSchemaError(
                    f"Intent {intent_id!r} arg {arg_name!r} has invalid type "
                    f"{arg_type!r}; expected one of {sorted(ALLOWED_ARG_TYPES)}"
                )

            required = arg_body.get("required")
            if not isinstance(required, bool):
                raise ArgSchemaError(
                    f"Intent {intent_id!r} arg {arg_name!r} required must be a bool"
                )

            omit = arg_body.get("omit", False)
            if not isinstance(omit, bool):
                raise ArgSchemaError(f"Intent {intent_id!r} arg {arg_name!r} omit must be a bool")

            values: tuple[str, ...] = ()
            if arg_type == "enum":
                values_raw = arg_body.get("values")
                if not isinstance(values_raw, list) or not values_raw:
                    raise ArgSchemaError(
                        f"Intent {intent_id!r} enum arg {arg_name!r} needs a non-empty values list"
                    )
                cleaned_values: list[str] = []
                for item in values_raw:
                    if not isinstance(item, str) or not item.strip():
                        raise ArgSchemaError(
                            f"Intent {intent_id!r} enum arg {arg_name!r} has a "
                            "non-string or empty value"
                        )
                    cleaned_values.append(item.strip())
                values = tuple(cleaned_values)

            args[arg_name] = ArgDef(
                name=arg_name,
                type=arg_type,
                required=required,
                omit=omit,
                values=values,
            )

        constraints_raw = body.get("constraints", [])
        if constraints_raw is None:
            constraints_raw = []
        if not isinstance(constraints_raw, list):
            raise ArgSchemaError(f"Intent {intent_id!r} constraints must be a list")

        xor_groups: list[tuple[str, ...]] = []
        for constraint in constraints_raw:
            if not isinstance(constraint, dict):
                raise ArgSchemaError(f"Intent {intent_id!r} constraint entries must be mappings")
            if "xor" not in constraint:
                raise ArgSchemaError(
                    f"Intent {intent_id!r} has unsupported constraint {constraint!r}"
                )
            xor_raw = constraint["xor"]
            if not isinstance(xor_raw, list) or len(xor_raw) < 2:
                raise ArgSchemaError(
                    f"Intent {intent_id!r} xor must be a list of at least two arg names"
                )
            xor_names: list[str] = []
            for name in xor_raw:
                if not isinstance(name, str) or name not in args:
                    raise ArgSchemaError(
                        f"Intent {intent_id!r} xor references unknown arg {name!r}"
                    )
                xor_names.append(name)
            xor_groups.append(tuple(xor_names))

        intents[intent_id] = IntentArgSchema(
            intent_id=intent_id,
            cara_action=cara_action.strip(),
            args=args,
            xor_groups=tuple(xor_groups),
        )

    return ArgSchemaBank(version=1, intents=intents, source_path=path)
