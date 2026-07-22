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
        predicted_intent="distance",
        distance=0.123,
        top3_intents=[("distance", 0.123), ("music_play", 0.456)],
        timestamp="2026-07-21T00:00:00+00:00",
    )
    assert path == tmp_path / "runs.tsv"
    lines = path.read_text(encoding="utf-8").splitlines()
    assert lines[0] == HEADER
    assert lines[0].split("\t") == list(TSV_COLUMNS)
    cols = lines[1].split("\t")
    assert len(cols) == len(TSV_COLUMNS)
    assert cols[0] == "2026-07-21T00:00:00+00:00"
    assert cols[4] == "type"
    assert cols[5] == "hello\\tworld\\n"
    assert cols[6] == "distance"
    assert cols[8] == "distance:0.123;music_play:0.456"
    assert cols[9] == ""
    assert cols[10] == ""


def test_append_run_second_row_no_duplicate_header(tmp_path: Path) -> None:
    append_run(
        tmp_path,
        embedder="hf",
        embedding_model="m",
        comparison_method="cosine_distance",
        input_mode="select",
        input_text="a",
        predicted_intent="x",
        distance=0.1,
        top3_intents="x:0.1",
        timestamp="t1",
    )
    append_run(
        tmp_path,
        embedder="hf",
        embedding_model="m",
        comparison_method="cosine_distance",
        input_mode="random",
        input_text="b",
        predicted_intent="y",
        distance=0.2,
        top3_intents="y:0.2",
        timestamp="t2",
    )
    lines = (tmp_path / "runs.tsv").read_text(encoding="utf-8").splitlines()
    assert lines[0] == HEADER
    assert len(lines) == 3
    assert lines[1].startswith("t1\t")
    assert lines[2].startswith("t2\t")
