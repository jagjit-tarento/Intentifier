"""Optional gold labels for batch eval (contracts §2)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


class GoldDataError(ValueError):
    """Invalid gold TSV."""


@dataclass(frozen=True)
class GoldMap:
    """sentence (stripped) -> intent_id."""

    labels: dict[str, str]
    source_path: Path

    def get(self, sentence: str) -> str | None:
        return self.labels.get(sentence.strip())

    def __len__(self) -> int:
        return len(self.labels)

    @classmethod
    def load(cls, path: Path) -> GoldMap:
        path = Path(path)
        if not path.is_file():
            raise GoldDataError(f"Gold file not found: {path}")

        labels: dict[str, str] = {}
        for line_no, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            stripped = raw.strip()
            if not stripped or stripped.startswith("#"):
                continue
            if "\t" not in stripped:
                raise GoldDataError(
                    f"{path}:{line_no}: expected sentence<TAB>intent_id, got {raw!r}"
                )
            sentence, intent_id = stripped.split("\t", 1)
            sentence = sentence.strip()
            intent_id = intent_id.strip()
            if not sentence or not intent_id:
                raise GoldDataError(f"{path}:{line_no}: empty sentence or intent_id")
            if sentence in labels:
                raise GoldDataError(f"{path}:{line_no}: duplicate sentence {sentence!r}")
            labels[sentence] = intent_id

        return cls(labels=labels, source_path=path)
