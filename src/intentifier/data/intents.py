"""Intent bank loading and validation (schema version 2)."""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass
from pathlib import Path

import yaml

logger = logging.getLogger(__name__)

ID_RE = re.compile(r"^[a-z][a-z0-9_]*$")


class IntentDataError(ValueError):
    """Invalid intents file."""


@dataclass(frozen=True)
class Intent:
    intent_id: str
    capability_id: str
    description: str
    examples: tuple[str, ...]


@dataclass(frozen=True)
class Capability:
    capability_id: str
    description: str
    intent_ids: tuple[str, ...]


@dataclass(frozen=True)
class IntentBank:
    version: int
    capabilities: dict[str, Capability]
    intents: dict[str, Intent]
    source_path: Path

    @property
    def intent_ids(self) -> list[str]:
        return list(self.intents.keys())

    @property
    def capability_ids(self) -> list[str]:
        return list(self.capabilities.keys())

    def __len__(self) -> int:
        return len(self.intents)

    def capability_of(self, intent_id: str) -> str:
        intent = self.intents.get(intent_id)
        if intent is None:
            raise KeyError(intent_id)
        return intent.capability_id

    @classmethod
    def load(cls, path: Path) -> IntentBank:
        path = Path(path)
        if not path.is_file():
            raise IntentDataError(f"Intents file not found: {path}")

        try:
            raw = yaml.safe_load(path.read_text(encoding="utf-8"))
        except yaml.YAMLError as exc:
            raise IntentDataError(f"Invalid YAML in {path}: {exc}") from exc

        if not isinstance(raw, dict):
            raise IntentDataError(f"Intents root must be a mapping in {path}")

        version = raw.get("version")
        if version == 1:
            raise IntentDataError(
                "Unsupported intents version=1; expected 2 "
                "(capability → intent hierarchy — INIT-INTENTIFIER-003)"
            )
        if version != 2:
            raise IntentDataError(f"Unsupported intents version={version!r}; expected 2")

        caps_raw = raw.get("capabilities")
        if not isinstance(caps_raw, dict) or not caps_raw:
            raise IntentDataError("capabilities must be a non-empty mapping")

        capabilities: dict[str, Capability] = {}
        intents: dict[str, Intent] = {}

        for capability_id, cap_body in caps_raw.items():
            capability_id = str(capability_id)
            if not ID_RE.match(capability_id):
                raise IntentDataError(
                    f"Invalid capability id {capability_id!r}; expected [a-z][a-z0-9_]*"
                )
            if not isinstance(cap_body, dict):
                raise IntentDataError(f"Capability {capability_id!r} body must be a mapping")

            cap_description = cap_body.get("description")
            if not isinstance(cap_description, str) or not cap_description.strip():
                raise IntentDataError(f"Capability {capability_id!r} needs a non-empty description")

            intents_raw = cap_body.get("intents")
            if not isinstance(intents_raw, dict) or not intents_raw:
                raise IntentDataError(
                    f"Capability {capability_id!r} needs a non-empty intents mapping"
                )

            intent_ids_for_cap: list[str] = []
            for intent_id, body in intents_raw.items():
                intent_id = str(intent_id)
                if not ID_RE.match(intent_id):
                    raise IntentDataError(
                        f"Invalid intent id {intent_id!r}; expected [a-z][a-z0-9_]*"
                    )
                if intent_id in intents:
                    raise IntentDataError(
                        f"Duplicate intent id {intent_id!r} "
                        f"(already under capability {intents[intent_id].capability_id!r})"
                    )
                if not isinstance(body, dict):
                    raise IntentDataError(f"Intent {intent_id!r} body must be a mapping")

                description = body.get("description")
                if not isinstance(description, str) or not description.strip():
                    raise IntentDataError(f"Intent {intent_id!r} needs a non-empty description")

                examples_raw = body.get("examples")
                if not isinstance(examples_raw, list) or not examples_raw:
                    raise IntentDataError(f"Intent {intent_id!r} needs a non-empty examples list")

                cleaned: list[str] = []
                seen: set[str] = set()
                for ex in examples_raw:
                    if not isinstance(ex, str):
                        raise IntentDataError(f"Intent {intent_id!r} has a non-string example")
                    text = ex.strip()
                    if not text:
                        raise IntentDataError(f"Intent {intent_id!r} has an empty example")
                    if text in seen:
                        logger.warning(
                            "Duplicate example for intent %s discarded: %r",
                            intent_id,
                            text,
                        )
                        continue
                    seen.add(text)
                    cleaned.append(text)

                if not cleaned:
                    raise IntentDataError(f"Intent {intent_id!r} has no usable examples")

                intents[intent_id] = Intent(
                    intent_id=intent_id,
                    capability_id=capability_id,
                    description=description.strip(),
                    examples=tuple(cleaned),
                )
                intent_ids_for_cap.append(intent_id)

            capabilities[capability_id] = Capability(
                capability_id=capability_id,
                description=cap_description.strip(),
                intent_ids=tuple(intent_ids_for_cap),
            )

        return cls(
            version=2,
            capabilities=capabilities,
            intents=intents,
            source_path=path,
        )
