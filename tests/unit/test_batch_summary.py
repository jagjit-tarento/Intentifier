"""Batch summary / accuracy math (no network)."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from intentifier.artifacts import hash_intents_file, save_artifacts
from intentifier.batch import (
    OVERALL_ID,
    BatchProbeResult,
    aggregate_summary,
    expected_capability,
    make_run_id,
    resolve_gold_and_correct,
    run_batch,
)
from intentifier.centroid import compute_capability_centroids, l2_normalize
from intentifier.classify import Prediction
from intentifier.config import Settings
from intentifier.data.gold import GoldMap
from intentifier.data.intents import IntentBank


class FakeEmbedder:
    name = "hf"
    model_id = "fake-mini"
    dim = 3

    def embed_texts(self, texts: list[str]) -> np.ndarray:
        rows = []
        for text in texts:
            lower = text.lower()
            if "mysore" in lower or "distance" in lower or "airport" in lower:
                rows.append([1.0, 0.0, 0.0])
            elif "song" in lower or "play" in lower:
                rows.append([0.0, 1.0, 0.0])
            else:
                rows.append([0.0, 0.0, 1.0])
        return np.asarray(rows, dtype=np.float32)


def _settings(tmp_path: Path) -> Settings:
    env = tmp_path / ".env"
    env.write_text(
        "\n".join(
            [
                "EMBEDDER=hf",
                "EMBEDDING_MODEL=fake-mini",
                "COMPARISON_METHOD=cosine_distance",
                "OPENAI_BASE_URL=https://api.openai.com/v1",
                "OPENAI_API_KEY=",
                f"INTENTS_PATH={tmp_path / 'intents.yaml'}",
                f"SENTENCES_PATH={tmp_path / 'sentences.txt'}",
                f"ARTIFACTS_DIR={tmp_path / 'artifacts'}",
                f"RESULTS_DIR={tmp_path / 'results'}",
                "VERIFY_HF=0",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    return Settings.load(env)


def _write_artifacts(tmp_path: Path) -> tuple[Path, Path]:
    intents = tmp_path / "intents.yaml"
    intents.write_text(
        """
version: 2
capabilities:
  navigation:
    description: nav
    intents:
      distance:
        description: d
        examples: ["How far is Mysore from here?"]
  media:
    description: media
    intents:
      music_play:
        description: m
        examples: ["Play a song"]
  time:
    description: time
    intents:
      locale_time:
        description: t
        examples: ["What time is it?"]
""",
        encoding="utf-8",
    )
    centroids = l2_normalize(
        np.asarray([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]], dtype=np.float32)
    )
    intent_ids = ["distance", "music_play", "locale_time"]
    intent_capability_ids = ["navigation", "media", "time"]
    capability_ids = ["navigation", "media", "time"]
    counts = np.asarray([1, 1, 1], dtype=np.int32)
    cap_centroids, cap_counts = compute_capability_centroids(
        intent_centroids=centroids,
        example_counts=counts,
        intent_capability_ids=intent_capability_ids,
        capability_ids=capability_ids,
    )
    out = tmp_path / "artifacts"
    save_artifacts(
        out,
        capability_ids=capability_ids,
        capability_centroids=cap_centroids,
        capability_example_counts=cap_counts,
        intent_ids=intent_ids,
        centroids=centroids,
        intent_capability_ids=intent_capability_ids,
        example_counts=counts,
        embedder=FakeEmbedder(),
        intents_path=intents,
        intents_hash=hash_intents_file(intents),
        example_count=3,
    )
    return out, intents


def test_make_run_id_format() -> None:
    rid = make_run_id()
    assert rid.endswith("Z")
    assert "T" in rid
    assert len(rid) == 16


def test_resolve_gold_exact_strip() -> None:
    gold = GoldMap(labels={"hello": "distance"}, source_path=Path("x"))
    assert resolve_gold_and_correct("  hello  ", "distance", gold) == ("distance", "true")
    assert resolve_gold_and_correct("hello", "music_play", gold) == ("distance", "false")
    assert resolve_gold_and_correct("missing", "distance", gold) == ("", "")
    assert resolve_gold_and_correct("hello", "distance", None) == ("", "")


def test_expected_capability_from_gold_intent(tmp_path: Path) -> None:
    intents = tmp_path / "intents.yaml"
    intents.write_text(
        """
version: 2
capabilities:
  vehicle_settings:
    description: settings
    intents:
      open_drive_settings:
        description: drive
        examples: ["Open drive settings"]
  navigation:
    description: nav
    intents:
      distance:
        description: d
        examples: ["How far?"]
""",
        encoding="utf-8",
    )
    bank = IntentBank.load(intents)
    assert expected_capability(bank, "open_drive_settings") == "vehicle_settings"
    assert expected_capability(bank, "distance") == "navigation"
    with pytest.raises(KeyError):
        expected_capability(bank, "unknown_intent")


def test_aggregate_summary_excludes_unlabeled() -> None:
    def probe(pred: str, gold: str, correct: str) -> BatchProbeResult:
        return BatchProbeResult(
            text="t",
            prediction=Prediction(
                capability_id="navigation",
                capability_distance=0.05,
                capability_top_k=[("navigation", 0.05)],
                intent_id=pred,
                distance=0.1,
                top_k=[(pred, 0.1)],
                embed_ms=0.0,
                classify_ms=0.0,
                total_ms=0.0,
            ),
            gold_intent=gold,
            correct=correct,
        )

    rows = aggregate_summary(
        [
            probe("distance", "distance", "true"),
            probe("distance", "distance", "true"),
            probe("music_play", "distance", "false"),
            probe("locale_time", "", ""),  # unlabeled
        ]
    )
    by_id = {r.intent_id: r for r in rows}
    assert by_id["distance"].count == 2
    assert by_id["distance"].correct_count == 2
    assert by_id["distance"].accuracy_field == "1.0"
    assert by_id["music_play"].count == 1
    assert by_id["music_play"].correct_count == 0
    assert by_id["music_play"].accuracy_field == "0.0"
    assert by_id["locale_time"].count == 1
    assert by_id["locale_time"].labeled_count == 0
    assert by_id["locale_time"].accuracy_field == ""
    overall = by_id[OVERALL_ID]
    assert overall.count == 4
    assert overall.correct_count == 2
    assert overall.labeled_count == 3
    assert abs(float(overall.accuracy_field) - (2 / 3)) < 1e-9


def test_run_batch_writes_runs_and_summary(tmp_path: Path) -> None:
    settings = _settings(tmp_path)
    artifacts, intents = _write_artifacts(tmp_path)
    gold_path = tmp_path / "gold.tsv"
    gold_path.write_text(
        "How far is Mysore from here?\tdistance\nPlay a song on Spotify\tmusic_play\n",
        encoding="utf-8",
    )
    gold = GoldMap.load(gold_path)
    sentences = [
        "How far is Mysore from here?",
        "Play a song on Spotify",
        "What time is it?",  # unlabeled in gold
    ]
    result = run_batch(
        sentences,
        settings,
        gold_map=gold,
        run_id="20260721T120000Z",
        artifacts_dir=artifacts,
        intents_path=intents,
        embedder=FakeEmbedder(),
    )
    assert result.summary_path.is_file()
    assert result.runs_path.is_file()
    runs = result.runs_path.read_text(encoding="utf-8").splitlines()
    assert len(runs) == 4  # header + 3
    assert all("\tbatch\t" in line for line in runs[1:])
    header = runs[0].split("\t")
    assert "embed_ms" in header
    assert "classify_ms" in header
    assert "total_ms" in header
    assert "args_json" in header
    assert "missing_required" in header
    assert "extract_confidence" in header
    assert "route" in header
    assert "tool_action" in header
    assert "llm_used" in header
    assert "response_text" in header
    assert header.index("correct") < header.index("embed_ms")
    assert header.index("total_ms") < header.index("args_json")
    by_rows = [dict(zip(header, line.split("\t"), strict=True)) for line in runs[1:]]
    distance_row = next(r for r in by_rows if r["predicted_intent"] == "distance")
    assert distance_row["args_json"] == '{"destination":"Mysore"}'
    assert distance_row["route"] in {"direct", "llm"}
    assert distance_row["extract_confidence"] != ""
    assert distance_row["llm_used"] in {"true", "false"}
    if distance_row["route"] == "direct":
        assert distance_row["tool_action"] == "navigation.distance"
        assert distance_row["llm_used"] == "false"
    else:
        assert distance_row["tool_action"] == "navigation.distance"
        assert distance_row["llm_used"] == "true"
    music_row = next(r for r in by_rows if r["predicted_intent"] == "music_play")
    assert music_row["args_json"] == '{"platform":"spotify","query":"song on Spotify"}'
    assert music_row["missing_required"] == ""
    assert music_row["route"] in {"direct", "llm"}
    assert music_row["tool_action"] == "media.play"
    assert music_row["llm_used"] in {"true", "false"}
    if music_row["route"] == "direct":
        assert music_row["llm_used"] == "false"
        assert "Invoked media.play" in music_row["response_text"]
    else:
        assert music_row["llm_used"] == "true"
    summary = result.summary_path.read_text(encoding="utf-8").splitlines()
    assert summary[0].startswith("intent_id")
    assert any(line.startswith(OVERALL_ID) for line in summary[1:])
    overall = next(r for r in result.summary_rows if r.intent_id == OVERALL_ID)
    assert overall.labeled_count == 2
    assert overall.correct_count == 2


def test_run_batch_on_progress(tmp_path: Path) -> None:
    settings = _settings(tmp_path)
    artifacts, intents = _write_artifacts(tmp_path)
    sentences = [
        "How far is Mysore from here?",
        "Play a song on Spotify",
        "What time is it?",
    ]
    seen: list[tuple[int, int, str]] = []

    def on_progress(i: int, n: int, text: str) -> None:
        seen.append((i, n, text))

    run_batch(
        sentences,
        settings,
        run_id="20260722T000000Z",
        artifacts_dir=artifacts,
        intents_path=intents,
        embedder=FakeEmbedder(),
        on_progress=on_progress,
    )
    assert len(seen) == 3
    assert [c[0] for c in seen] == [1, 2, 3]
    assert all(c[1] == 3 for c in seen)
    assert seen[0][2] == sentences[0]


def test_default_gold_path(tmp_path: Path, monkeypatch) -> None:
    from intentifier.batch import default_gold_path

    monkeypatch.chdir(tmp_path)
    assert default_gold_path() is None
    data = tmp_path / "data"
    data.mkdir()
    gold = data / "sentences_gold.tsv"
    gold.write_text("a\tb\n", encoding="utf-8")
    assert default_gold_path() == Path("data/sentences_gold.tsv")
    assert default_gold_path().resolve() == gold.resolve()
