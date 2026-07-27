"""Unit tests for results TSV logging."""

from __future__ import annotations

from pathlib import Path

from intentifier.logging_tsv import HEADER, TSV_COLUMNS, append_run, escape_field, format_top3


def test_escape_field_tabs_and_newlines() -> None:
    assert escape_field("a\tb\nc") == "a\\tb\\nc"
    assert "\t" not in escape_field("has\ttab")
    assert "\n" not in escape_field("has\nline")


def test_format_top3() -> None:
    assert format_top3([("distance", 0.1), ("music_play", 0.2)]) == "distance:0.1;music_play:0.2"


def test_append_run_writes_header_then_row(tmp_path: Path) -> None:
    path = append_run(
        tmp_path,
        embedder="hf",
        embedding_model="fake-mini",
        comparison_method="cosine_distance",
        input_mode="type",
        input_text="hello\tworld\n",
        predicted_capability="navigation",
        capability_distance=0.05,
        top3_capabilities=[("navigation", 0.05), ("media", 0.4)],
        predicted_intent="distance",
        distance=0.123,
        top3_intents=[("distance", 0.123), ("music_play", 0.456)],
        embed_ms=1.5,
        classify_ms=0.25,
        total_ms=1.75,
        timestamp="2026-07-21T00:00:00+00:00",
    )
    assert path == tmp_path / "runs.tsv"
    lines = path.read_text(encoding="utf-8").splitlines()
    assert lines[0] == HEADER
    assert lines[0].split("\t") == list(TSV_COLUMNS)
    assert "predicted_capability" in TSV_COLUMNS
    assert "capability_distance" in TSV_COLUMNS
    assert "top3_capabilities" in TSV_COLUMNS
    assert "embed_ms" in TSV_COLUMNS
    assert "classify_ms" in TSV_COLUMNS
    assert "total_ms" in TSV_COLUMNS
    assert "args_json" in TSV_COLUMNS
    assert "missing_required" in TSV_COLUMNS
    assert "extract_confidence" in TSV_COLUMNS
    assert "route" in TSV_COLUMNS
    assert "tool_action" in TSV_COLUMNS
    assert "llm_used" in TSV_COLUMNS
    assert "response_text" in TSV_COLUMNS
    assert TSV_COLUMNS.index("correct") < TSV_COLUMNS.index("embed_ms")
    assert TSV_COLUMNS.index("embed_ms") < TSV_COLUMNS.index("classify_ms")
    assert TSV_COLUMNS.index("classify_ms") < TSV_COLUMNS.index("total_ms")
    assert TSV_COLUMNS.index("total_ms") < TSV_COLUMNS.index("args_json")
    assert TSV_COLUMNS.index("args_json") < TSV_COLUMNS.index("missing_required")
    assert TSV_COLUMNS.index("missing_required") < TSV_COLUMNS.index("extract_confidence")
    assert TSV_COLUMNS.index("extract_confidence") < TSV_COLUMNS.index("route")
    assert TSV_COLUMNS.index("route") < TSV_COLUMNS.index("tool_action")
    assert TSV_COLUMNS.index("tool_action") < TSV_COLUMNS.index("llm_used")
    assert TSV_COLUMNS.index("llm_used") < TSV_COLUMNS.index("response_text")
    cols = lines[1].split("\t")
    assert len(cols) == len(TSV_COLUMNS)
    by_name = dict(zip(TSV_COLUMNS, cols, strict=True))
    assert by_name["timestamp"] == "2026-07-21T00:00:00+00:00"
    assert by_name["input_mode"] == "type"
    assert by_name["input_text"] == "hello\\tworld\\n"
    assert by_name["predicted_capability"] == "navigation"
    assert by_name["capability_distance"] == "0.05"
    assert by_name["top3_capabilities"] == "navigation:0.05;media:0.4"
    assert by_name["predicted_intent"] == "distance"
    assert by_name["top3_intents"] == "distance:0.123;music_play:0.456"
    assert by_name["gold_intent"] == ""
    assert by_name["correct"] == ""
    assert by_name["embed_ms"] == "1.5"
    assert by_name["classify_ms"] == "0.25"
    assert by_name["total_ms"] == "1.75"
    assert by_name["args_json"] == "{}"
    assert by_name["missing_required"] == ""
    assert by_name["extract_confidence"] == ""
    assert by_name["route"] == ""
    assert by_name["tool_action"] == ""
    assert by_name["llm_used"] == ""
    assert by_name["response_text"] == ""


def test_append_run_second_row_no_duplicate_header(tmp_path: Path) -> None:
    append_run(
        tmp_path,
        embedder="hf",
        embedding_model="m",
        comparison_method="cosine_distance",
        input_mode="select",
        input_text="a",
        predicted_capability="navigation",
        capability_distance=0.1,
        top3_capabilities="navigation:0.1",
        predicted_intent="x",
        distance=0.1,
        top3_intents="x:0.1",
        embed_ms=0.0,
        classify_ms=0.0,
        total_ms=0.0,
        timestamp="t1",
    )
    append_run(
        tmp_path,
        embedder="hf",
        embedding_model="m",
        comparison_method="cosine_distance",
        input_mode="random",
        input_text="b",
        predicted_capability="media",
        capability_distance=0.2,
        top3_capabilities="media:0.2",
        predicted_intent="y",
        distance=0.2,
        top3_intents="y:0.2",
        embed_ms=2.0,
        classify_ms=0.5,
        total_ms=2.5,
        timestamp="t2",
    )
    lines = (tmp_path / "runs.tsv").read_text(encoding="utf-8").splitlines()
    assert lines[0] == HEADER
    assert len(lines) == 3
    assert lines[1].startswith("t1\t")
    assert lines[2].startswith("t2\t")
    cols = lines[2].split("\t")
    by_name = dict(zip(TSV_COLUMNS, cols, strict=True))
    assert by_name["embed_ms"] == "2.0"
    assert by_name["classify_ms"] == "0.5"
    assert by_name["total_ms"] == "2.5"
    assert by_name["args_json"] == "{}"
    assert by_name["missing_required"] == ""
    assert by_name["extract_confidence"] == ""
    assert by_name["route"] == ""
    assert by_name["tool_action"] == ""
    assert by_name["llm_used"] == ""
    assert by_name["response_text"] == ""


def test_append_run_args_columns(tmp_path: Path) -> None:
    path = append_run(
        tmp_path,
        embedder="hf",
        embedding_model="m",
        comparison_method="cosine_distance",
        input_mode="type",
        input_text="How far is Mysore?",
        predicted_capability="navigation",
        capability_distance=0.05,
        top3_capabilities="navigation:0.05",
        predicted_intent="distance",
        distance=0.1,
        top3_intents="distance:0.1",
        embed_ms=0.0,
        classify_ms=0.0,
        total_ms=0.0,
        args_json='{"destination":"Mysore"}',
        missing_required="",
        extract_confidence="0.96",
        route="direct",
        tool_action="navigation.distance",
        llm_used="false",
        response_text='Invoked navigation.distance with {"destination":"Mysore"}',
        timestamp="t",
    )
    cols = path.read_text(encoding="utf-8").splitlines()[1].split("\t")
    by_name = dict(zip(TSV_COLUMNS, cols, strict=True))
    assert by_name["args_json"] == '{"destination":"Mysore"}'
    assert by_name["missing_required"] == ""
    assert by_name["extract_confidence"] == "0.96"
    assert by_name["route"] == "direct"
    assert by_name["tool_action"] == "navigation.distance"
    assert by_name["llm_used"] == "false"
    assert "Invoked navigation.distance" in by_name["response_text"]
