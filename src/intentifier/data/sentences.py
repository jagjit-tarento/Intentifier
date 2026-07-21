"""Sentence bank loading."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


class SentenceDataError(ValueError):
    """Invalid sentences file."""


@dataclass(frozen=True)
class SentenceBank:
    sentences: tuple[str, ...]
    source_path: Path

    def __len__(self) -> int:
        return len(self.sentences)

    @classmethod
    def load(cls, path: Path) -> SentenceBank:
        path = Path(path)
        if not path.is_file():
            raise SentenceDataError(f"Sentences file not found: {path}")

        lines: list[str] = []
        for line in path.read_text(encoding="utf-8").splitlines():
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            lines.append(stripped)

        return cls(sentences=tuple(lines), source_path=path)
