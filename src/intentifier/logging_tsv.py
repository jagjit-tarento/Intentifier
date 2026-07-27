"""Append-only results TSV writer (contracts §5)."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

TSV_COLUMNS = (
    "timestamp",
    "embedder",
    "embedding_model",
    "comparison_method",
    "input_mode",
    "input_text",
    "predicted_capability",
    "capability_distance",
    "top3_capabilities",
    "predicted_intent",
    "distance",
    "top3_intents",
    "gold_intent",
    "correct",
    "embed_ms",
    "classify_ms",
    "total_ms",
    "args_json",
    "missing_required",
    "extract_confidence",
    "route",
    "tool_action",
    "llm_used",
    "response_text",
)

HEADER = "\t".join(TSV_COLUMNS)


def escape_field(value: str) -> str:
    """Escape tabs and newlines so a field stays on one TSV cell."""
    return (
        str(value)
        .replace("\\", "\\\\")
        .replace("\t", "\\t")
        .replace("\n", "\\n")
        .replace("\r", "\\r")
    )


def format_top3(top_k: list[tuple[str, float]]) -> str:
    """Format top-k as id:dist;id:dist;id:dist."""
    return ";".join(f"{item_id}:{distance}" for item_id, distance in top_k)


def runs_tsv_path(results_dir: Path) -> Path:
    return Path(results_dir) / "runs.tsv"


def append_run(
    results_dir: Path,
    *,
    embedder: str,
    embedding_model: str,
    comparison_method: str,
    input_mode: str,
    input_text: str,
    predicted_capability: str,
    capability_distance: float,
    top3_capabilities: str | list[tuple[str, float]],
    predicted_intent: str,
    distance: float,
    top3_intents: str | list[tuple[str, float]],
    embed_ms: float,
    classify_ms: float,
    total_ms: float,
    gold_intent: str = "",
    correct: str = "",
    args_json: str = "{}",
    missing_required: str = "",
    extract_confidence: str = "",
    route: str = "",
    tool_action: str = "",
    llm_used: str = "",
    response_text: str = "",
    timestamp: str | None = None,
) -> Path:
    """Create results_dir if needed; write header if missing; append one row."""
    results_dir = Path(results_dir)
    results_dir.mkdir(parents=True, exist_ok=True)
    path = runs_tsv_path(results_dir)

    if isinstance(top3_capabilities, list):
        top3_cap_field = format_top3(top3_capabilities)
    else:
        top3_cap_field = top3_capabilities

    if isinstance(top3_intents, list):
        top3_field = format_top3(top3_intents)
    else:
        top3_field = top3_intents

    ts = timestamp if timestamp is not None else datetime.now(UTC).isoformat()
    row = "\t".join(
        [
            escape_field(ts),
            escape_field(embedder),
            escape_field(embedding_model),
            escape_field(comparison_method),
            escape_field(input_mode),
            escape_field(input_text),
            escape_field(predicted_capability),
            escape_field(f"{capability_distance}"),
            escape_field(top3_cap_field),
            escape_field(predicted_intent),
            escape_field(f"{distance}"),
            escape_field(top3_field),
            escape_field(gold_intent),
            escape_field(correct),
            escape_field(f"{embed_ms}"),
            escape_field(f"{classify_ms}"),
            escape_field(f"{total_ms}"),
            escape_field(args_json),
            escape_field(missing_required),
            escape_field(extract_confidence),
            escape_field(route),
            escape_field(tool_action),
            escape_field(llm_used),
            escape_field(response_text),
        ]
    )

    write_header = not path.is_file() or path.stat().st_size == 0
    with path.open("a", encoding="utf-8") as fh:
        if write_header:
            fh.write(HEADER + "\n")
        fh.write(row + "\n")
    return path
