"""Arg schema SSOT loading and validation (INIT-INTENTIFIER-006 W1)."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import yaml

ID_RE = re.compile(r"^[a-z][a-z0-9_]*$")
ARG_NAME_RE = ID_RE

DEFAULT_ARG_SCHEMAS_PATH = Path("data/arg_schemas.yaml")
SLICE_INTENT_IDS = frozenset({"navigate_direct", "distance", "set_reminder"})
ALLOWED_ARG_TYPES = frozenset({"place", "text", "enum", "clock_or_datetime", "duration"})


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


def load_arg_schemas(path: Path | None = None) -> ArgSchemaBank:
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
    if keys != SLICE_INTENT_IDS:
        raise ArgSchemaError(
            f"intents must be exactly {sorted(SLICE_INTENT_IDS)}; got {sorted(keys)}"
        )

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
        if not isinstance(args_raw, dict) or not args_raw:
            raise ArgSchemaError(f"Intent {intent_id!r} needs a non-empty args mapping")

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
