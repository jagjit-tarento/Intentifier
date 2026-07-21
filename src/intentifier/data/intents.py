"""Intent bank loading and validation."""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass
from pathlib import Path

import yaml

logger = logging.getLogger(__name__)

INTENT_ID_RE = re.compile(r"^[a-z][a-z0-9_]*$")


class IntentDataError(ValueError):
    """Invalid intents file."""


@dataclass(frozen=True)
class Intent:
    intent_id: str
    description: str
    examples: tuple[str, ...]


@dataclass(frozen=True)
class IntentBank:
    version: int
    intents: dict[str, Intent]
    source_path: Path

    @property
    def intent_ids(self) -> list[str]:
        return list(self.intents.keys())

    def __len__(self) -> int:
        return len(self.intents)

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
        if version != 1:
            raise IntentDataError(f"Unsupported intents version={version!r}; expected 1")

        intents_raw = raw.get("intents")
        if not isinstance(intents_raw, dict) or not intents_raw:
            raise IntentDataError("intents must be a non-empty mapping")

        intents: dict[str, Intent] = {}
        for intent_id, body in intents_raw.items():
            intent_id = str(intent_id)
            if not INTENT_ID_RE.match(intent_id):
                raise IntentDataError(f"Invalid intent id {intent_id!r}; expected [a-z][a-z0-9_]*")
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
                    logger.warning("Duplicate example for intent %s discarded: %r", intent_id, text)
                    continue
                seen.add(text)
                cleaned.append(text)

            if not cleaned:
                raise IntentDataError(f"Intent {intent_id!r} has no usable examples")

            intents[intent_id] = Intent(
                intent_id=intent_id,
                description=description.strip(),
                examples=tuple(cleaned),
            )

        return cls(version=1, intents=intents, source_path=path)
