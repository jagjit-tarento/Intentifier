"""Batch classify over a sentence bank with optional gold and summary TSV."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from intentifier.artifacts import ArtifactBundle
from intentifier.classify import Prediction, classify
from intentifier.config import Settings
from intentifier.data.gold import GoldMap
from intentifier.data.intents import IntentBank
from intentifier.embedders.factory import build_embedder
from intentifier.logging_tsv import append_run
from intentifier.pipeline import args_result_for_prediction, format_args_for_tsv
from intentifier.route import choose_route, extract_confidence
from intentifier.tools import build_tool_port, invoke_for_route

SUMMARY_COLUMNS = ("intent_id", "count", "correct_count", "accuracy")
SUMMARY_HEADER = "\t".join(SUMMARY_COLUMNS)
OVERALL_ID = "__overall__"

ProgressCallback = Callable[[int, int, str], None]


def make_run_id(when: datetime | None = None) -> str:
    """UTC filesystem-safe run id: YYYYMMDDTHHMMSSZ."""
    dt = when if when is not None else datetime.now(UTC)
    return dt.astimezone(UTC).strftime("%Y%m%dT%H%M%SZ")


def default_gold_path() -> Path | None:
    """Return data/sentences_gold.tsv if present (cwd-relative candidates)."""
    for candidate in (Path("data/sentences_gold.tsv"), Path.cwd() / "data" / "sentences_gold.tsv"):
        if candidate.is_file():
            return candidate
    return None


@dataclass(frozen=True)
class BatchProbeResult:
    text: str
    prediction: Prediction
    gold_intent: str
    correct: str


@dataclass(frozen=True)
class SummaryRow:
    intent_id: str
    count: int
    correct_count: int
    labeled_count: int

    @property
    def accuracy_field(self) -> str:
        if self.labeled_count == 0:
            return ""
        return str(self.correct_count / self.labeled_count)


@dataclass(frozen=True)
class BatchResult:
    run_id: str
    probes: tuple[BatchProbeResult, ...]
    summary_rows: tuple[SummaryRow, ...]
    summary_path: Path
    runs_path: Path


def resolve_gold_and_correct(
    text: str,
    predicted_intent: str,
    gold_map: GoldMap | None,
) -> tuple[str, str]:
    """Exact strip match; unlabeled → empty gold and correct."""
    if gold_map is None:
        return "", ""
    gold = gold_map.get(text)
    if gold is None:
        return "", ""
    correct = "true" if gold == predicted_intent else "false"
    return gold, correct


def expected_capability(bank: IntentBank, gold_intent: str) -> str:
    """Derive gold capability id from a gold intent id via the v2 bank map.

    Gold labels remain intent_id (contracts); capability is looked up for
    accuracy splits / asserts. Raises KeyError if gold_intent is unknown.
    """
    return bank.capability_of(gold_intent)


def aggregate_summary(probes: list[BatchProbeResult]) -> list[SummaryRow]:
    """Per predicted intent + __overall__; unlabeled excluded from accuracy denom."""
    per: dict[str, list[int]] = defaultdict(lambda: [0, 0, 0])  # count, correct, labeled

    overall_correct = 0
    overall_labeled = 0

    for probe in probes:
        bucket = per[probe.prediction.intent_id]
        bucket[0] += 1
        if probe.gold_intent:
            bucket[2] += 1
            overall_labeled += 1
            if probe.correct == "true":
                bucket[1] += 1
                overall_correct += 1

    rows = [
        SummaryRow(
            intent_id=intent_id,
            count=vals[0],
            correct_count=vals[1],
            labeled_count=vals[2],
        )
        for intent_id, vals in sorted(per.items())
    ]
    rows.append(
        SummaryRow(
            intent_id=OVERALL_ID,
            count=len(probes),
            correct_count=overall_correct,
            labeled_count=overall_labeled,
        )
    )
    return rows


def write_summary(results_dir: Path, run_id: str, rows: list[SummaryRow]) -> Path:
    results_dir = Path(results_dir)
    results_dir.mkdir(parents=True, exist_ok=True)
    path = results_dir / f"summary_{run_id}.tsv"
    lines = [SUMMARY_HEADER]
    for row in rows:
        lines.append(
            "\t".join(
                [
                    row.intent_id,
                    str(row.count),
                    str(row.correct_count),
                    row.accuracy_field,
                ]
            )
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def run_batch(
    sentences: list[str] | tuple[str, ...],
    settings: Settings,
    *,
    gold_map: GoldMap | None = None,
    run_id: str | None = None,
    artifacts_dir: Path | None = None,
    intents_path: Path | None = None,
    embedder=None,
    bundle: ArtifactBundle | None = None,
    on_progress: ProgressCallback | None = None,
) -> BatchResult:
    """Classify each sentence, append runs.tsv, write summary_<run_id>.tsv.

    If ``on_progress`` is set, it is called after each probe as
    ``on_progress(i, n, text)`` with 1-based ``i`` and ``n=len(sentences)``.
    """
    rid = run_id if run_id is not None else make_run_id()
    art_dir = Path(artifacts_dir) if artifacts_dir is not None else Path(settings.artifacts_dir)
    intents = Path(intents_path) if intents_path is not None else Path(settings.intents_path)
    active = embedder if embedder is not None else build_embedder(settings)

    sentence_list = list(sentences)
    n = len(sentence_list)
    probes: list[BatchProbeResult] = []
    runs_path: Path | None = None
    tool_port = build_tool_port(settings)
    for i, text in enumerate(sentence_list, start=1):
        prediction = classify(
            text,
            settings=settings,
            artifacts_dir=art_dir,
            intents_path=intents,
            embedder=active,
            bundle=bundle,
        )
        gold_intent, correct = resolve_gold_and_correct(text, prediction.intent_id, gold_map)
        args_result = args_result_for_prediction(text, prediction.intent_id)
        args_json, missing_required = format_args_for_tsv(args_result)
        confidence = extract_confidence(prediction, args_result)
        route = choose_route(
            prediction,
            args_result,
            confidence=confidence,
            tau=settings.route_confidence_tau,
            intent_margin_min=settings.route_intent_margin_min,
            capability_margin_min=settings.route_capability_margin_min,
        )
        _tool_result, tool_action = invoke_for_route(route, args_result, tool_port)
        runs_path = append_run(
            settings.results_dir,
            embedder=settings.embedder,
            embedding_model=settings.embedding_model,
            comparison_method=settings.comparison_method,
            input_mode="batch",
            input_text=text,
            predicted_capability=prediction.capability_id,
            capability_distance=prediction.capability_distance,
            top3_capabilities=list(prediction.capability_top_k),
            predicted_intent=prediction.intent_id,
            distance=prediction.distance,
            top3_intents=list(prediction.top_k),
            gold_intent=gold_intent,
            correct=correct,
            embed_ms=prediction.embed_ms,
            classify_ms=prediction.classify_ms,
            total_ms=prediction.total_ms,
            args_json=args_json,
            missing_required=missing_required,
            extract_confidence=f"{confidence}",
            route=route,
            tool_action=tool_action,
        )
        probes.append(
            BatchProbeResult(
                text=text,
                prediction=prediction,
                gold_intent=gold_intent,
                correct=correct,
            )
        )
        if on_progress is not None:
            on_progress(i, n, text)

    summary_rows = aggregate_summary(probes)
    summary_path = write_summary(settings.results_dir, rid, summary_rows)
    if runs_path is None:
        # Empty batch still creates an empty-capable results dir marker via summary only.
        runs_path = Path(settings.results_dir) / "runs.tsv"

    return BatchResult(
        run_id=rid,
        probes=tuple(probes),
        summary_rows=tuple(summary_rows),
        summary_path=summary_path,
        runs_path=runs_path,
    )
