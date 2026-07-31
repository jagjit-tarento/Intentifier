"""Stratified assistant_eval TSV loader and classify metrics (contracts §5f)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

REQUIRED_COLUMNS = (
    "utterance",
    "expected_capability",
    "expected_intent",
    "args_json",
    "missing_required",
    "route_class",
)

# Treat these as "no gold yet" for optional columns (W3–W4).
_EMPTY_MARKERS = frozenset({"", "-", "na", "n/a", "none"})


@dataclass(frozen=True)
class EvalRow:
    utterance: str
    expected_capability: str
    expected_intent: str
    args_json: str
    missing_required: str
    route_class: str
    line_no: int


@dataclass(frozen=True)
class EvalPrediction:
    capability_id: str
    intent_id: str
    embed_ms: float = 0.0
    classify_ms: float = 0.0


@dataclass(frozen=True)
class EvalMetrics:
    n: int
    capability_top1: float
    intent_top1: float
    capability_correct: int
    intent_correct: int
    embed_ms_p50: float | None
    embed_ms_p95: float | None
    embed_ms_mean: float | None


def _is_empty(value: str) -> bool:
    return value.strip().lower() in _EMPTY_MARKERS


def load_assistant_eval(path: Path) -> list[EvalRow]:
    """Load §5f TSV. Skips blank lines and ``#`` comments."""
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"assistant_eval fixture not found: {path}")

    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines:
        raise ValueError(f"empty assistant_eval fixture: {path}")

    header_idx = 0
    while header_idx < len(lines) and (
        not lines[header_idx].strip() or lines[header_idx].lstrip().startswith("#")
    ):
        header_idx += 1
    if header_idx >= len(lines):
        raise ValueError(f"no header row in assistant_eval fixture: {path}")

    header = lines[header_idx].split("\t")
    if header != list(REQUIRED_COLUMNS):
        raise ValueError(
            f"assistant_eval header mismatch in {path}: got {header!r}, "
            f"expected {list(REQUIRED_COLUMNS)!r}"
        )

    rows: list[EvalRow] = []
    for offset, raw in enumerate(lines[header_idx + 1 :], start=header_idx + 2):
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        parts = raw.split("\t")
        if len(parts) != len(REQUIRED_COLUMNS):
            raise ValueError(
                f"{path}:{offset}: expected {len(REQUIRED_COLUMNS)} columns, got {len(parts)}"
            )
        utterance, cap, intent, args_json, missing, route = (p.strip() for p in parts)
        if not utterance:
            raise ValueError(f"{path}:{offset}: empty utterance")
        if _is_empty(cap) or _is_empty(intent):
            raise ValueError(f"{path}:{offset}: expected_capability/intent required")
        rows.append(
            EvalRow(
                utterance=utterance,
                expected_capability=cap,
                expected_intent=intent,
                args_json="{}" if _is_empty(args_json) else args_json,
                missing_required="" if _is_empty(missing) else missing,
                route_class="" if _is_empty(route) else route,
                line_no=offset,
            )
        )

    if not rows:
        raise ValueError(f"no data rows in assistant_eval fixture: {path}")
    return rows


def _percentile(sorted_vals: list[float], pct: float) -> float:
    if not sorted_vals:
        raise ValueError("empty series")
    if len(sorted_vals) == 1:
        return sorted_vals[0]
    rank = (pct / 100.0) * (len(sorted_vals) - 1)
    lo = int(rank)
    hi = min(lo + 1, len(sorted_vals) - 1)
    frac = rank - lo
    return sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac


def score_predictions(
    rows: list[EvalRow],
    predictions: list[EvalPrediction],
) -> EvalMetrics:
    """Capability / intent top-1 and embed_ms percentiles (optional timings)."""
    if len(rows) != len(predictions):
        raise ValueError(f"row/prediction length mismatch: {len(rows)} vs {len(predictions)}")
    if not rows:
        raise ValueError("empty eval set")

    cap_ok = 0
    intent_ok = 0
    embed_ms: list[float] = []
    for row, pred in zip(rows, predictions, strict=True):
        if pred.capability_id == row.expected_capability:
            cap_ok += 1
        if pred.intent_id == row.expected_intent:
            intent_ok += 1
        if pred.embed_ms > 0:
            embed_ms.append(float(pred.embed_ms))

    n = len(rows)
    embed_sorted = sorted(embed_ms)
    return EvalMetrics(
        n=n,
        capability_top1=cap_ok / n,
        intent_top1=intent_ok / n,
        capability_correct=cap_ok,
        intent_correct=intent_ok,
        embed_ms_p50=_percentile(embed_sorted, 50) if embed_sorted else None,
        embed_ms_p95=_percentile(embed_sorted, 95) if embed_sorted else None,
        embed_ms_mean=(sum(embed_sorted) / len(embed_sorted)) if embed_sorted else None,
    )


@dataclass(frozen=True)
class CapabilityScore:
    """Per-capability classify accuracy (INIT-010 W6 acceptance report)."""

    capability_id: str
    n: int
    capability_top1: float
    intent_top1: float
    capability_correct: int
    intent_correct: int


def capability_coverage(rows: list[EvalRow]) -> set[str]:
    return {r.expected_capability for r in rows}


def score_by_capability(
    rows: list[EvalRow],
    predictions: list[EvalPrediction],
) -> list[CapabilityScore]:
    """Per expected_capability top-1 rates; sorted by capability_id."""
    if len(rows) != len(predictions):
        raise ValueError(f"row/prediction length mismatch: {len(rows)} vs {len(predictions)}")
    if not rows:
        raise ValueError("empty eval set")

    buckets: dict[str, list[tuple[EvalRow, EvalPrediction]]] = {}
    for row, pred in zip(rows, predictions, strict=True):
        buckets.setdefault(row.expected_capability, []).append((row, pred))

    out: list[CapabilityScore] = []
    for cap_id in sorted(buckets):
        pairs = buckets[cap_id]
        n = len(pairs)
        cap_ok = sum(1 for row, pred in pairs if pred.capability_id == row.expected_capability)
        intent_ok = sum(1 for row, pred in pairs if pred.intent_id == row.expected_intent)
        out.append(
            CapabilityScore(
                capability_id=cap_id,
                n=n,
                capability_top1=cap_ok / n,
                intent_top1=intent_ok / n,
                capability_correct=cap_ok,
                intent_correct=intent_ok,
            )
        )
    return out


def run_suite_classify(
    rows: list[EvalRow],
    *,
    settings: object,
    artifacts_dir: Path,
    intents_path: Path,
    embedder: object,
) -> tuple[list[EvalPrediction], EvalMetrics]:
    """Classify each suite row; return predictions + metrics.

    ``settings`` / ``embedder`` are typed loosely to avoid circular imports at
    module load; callers pass ``Settings`` and an ``Embedder``.
    """
    from intentifier.classify import classify

    predictions: list[EvalPrediction] = []
    for row in rows:
        pred = classify(
            row.utterance,
            settings=settings,  # type: ignore[arg-type]
            artifacts_dir=Path(artifacts_dir),
            intents_path=Path(intents_path),
            embedder=embedder,
        )
        predictions.append(
            EvalPrediction(
                capability_id=pred.capability_id,
                intent_id=pred.intent_id,
                embed_ms=pred.embed_ms,
                classify_ms=pred.classify_ms,
            )
        )
    return predictions, score_predictions(rows, predictions)
