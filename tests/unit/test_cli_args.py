"""CLI arg parsing and mode dispatch (mocked classify — no network)."""

from __future__ import annotations

from pathlib import Path

import pytest
from typer.testing import CliRunner

from intentifier.classify import Prediction
from intentifier.cli import app
from intentifier.config import Settings

runner = CliRunner()


def _settings(tmp_path: Path) -> Settings:
    sentences = tmp_path / "sentences.txt"
    sentences.write_text(
        "How far is Mysore from here?\nPlay a song\nWho is the Prime Minister?\n",
        encoding="utf-8",
    )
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
                f"SENTENCES_PATH={sentences}",
                f"ARTIFACTS_DIR={tmp_path / 'artifacts'}",
                f"RESULTS_DIR={tmp_path / 'results'}",
                "VERIFY_HF=0",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    (tmp_path / "intents.yaml").write_text("version: 1\nintents: {}\n", encoding="utf-8")
    return Settings.load(env)


@pytest.fixture
def fake_prediction() -> Prediction:
    return Prediction(
        intent_id="distance",
        distance=0.05,
        top_k=[("distance", 0.05), ("music_play", 0.4)],
    )


def test_type_dispatches_and_logs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fake_prediction: Prediction
) -> None:
    settings = _settings(tmp_path)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("intentifier.cli.Settings.load", lambda env_path=None: settings)

    calls: list[str] = []

    def fake_classify(text, **kwargs):
        calls.append(text)
        return fake_prediction

    monkeypatch.setattr("intentifier.pipeline.classify", fake_classify)

    result = runner.invoke(app, ["type", "How far is Mysore from here?"])
    assert result.exit_code == 0, result.output
    assert calls == ["How far is Mysore from here?"]
    assert "distance" in result.output
    tsv = (tmp_path / "results" / "runs.tsv").read_text(encoding="utf-8").splitlines()
    assert len(tsv) == 2
    assert "\ttype\t" in tsv[1]


def test_select_index(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fake_prediction: Prediction
) -> None:
    settings = _settings(tmp_path)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("intentifier.cli.Settings.load", lambda env_path=None: settings)
    monkeypatch.setattr("intentifier.pipeline.classify", lambda text, **kwargs: fake_prediction)

    result = runner.invoke(app, ["select", "--index", "1"])
    assert result.exit_code == 0, result.output
    assert "Play a song" in result.output
    row = (tmp_path / "results" / "runs.tsv").read_text(encoding="utf-8").splitlines()[1]
    assert "\tselect\t" in row
    assert "Play a song" in row


def test_select_index_oob(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    settings = _settings(tmp_path)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("intentifier.cli.Settings.load", lambda env_path=None: settings)

    result = runner.invoke(app, ["select", "--index", "99"])
    assert result.exit_code == 1
    assert "out of range" in result.output.lower() or "out of range" in str(result.exception or "")


def test_random_seed_reproducible(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fake_prediction: Prediction
) -> None:
    settings = _settings(tmp_path)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("intentifier.cli.Settings.load", lambda env_path=None: settings)

    texts: list[str] = []

    def fake_classify(text, **kwargs):
        texts.append(text)
        return fake_prediction

    monkeypatch.setattr("intentifier.pipeline.classify", fake_classify)

    r1 = runner.invoke(app, ["random", "--seed", "42"])
    r2 = runner.invoke(app, ["random", "--seed", "42"])
    assert r1.exit_code == 0, r1.output
    assert r2.exit_code == 0, r2.output
    assert texts[0] == texts[1]
    row = (tmp_path / "results" / "runs.tsv").read_text(encoding="utf-8").splitlines()[1]
    assert "\trandom\t" in row


def test_help() -> None:
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "type" in result.output
    assert "select" in result.output
    assert "random" in result.output
    assert "batch" in result.output


def test_batch_dispatches_with_gold(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fake_prediction: Prediction
) -> None:
    settings = _settings(tmp_path)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("intentifier.cli.Settings.load", lambda env_path=None: settings)
    monkeypatch.setattr("intentifier.batch.classify", lambda text, **kwargs: fake_prediction)
    monkeypatch.setattr("intentifier.batch.build_embedder", lambda settings: object())

    gold = tmp_path / "gold.tsv"
    gold.write_text("How far is Mysore from here?\tdistance\n", encoding="utf-8")
    sentences = tmp_path / "sentences.txt"

    result = runner.invoke(
        app,
        ["batch", "--sentences", str(sentences), "--gold", str(gold)],
    )
    assert result.exit_code == 0, result.output
    assert "Batch summary" in result.output or "__overall__" in result.output
    runs = (tmp_path / "results" / "runs.tsv").read_text(encoding="utf-8").splitlines()
    assert len(runs) == 4  # header + 3 sentences
    assert all("\tbatch\t" in line for line in runs[1:])
    summaries = list((tmp_path / "results").glob("summary_*.tsv"))
    assert len(summaries) == 1
    assert "__overall__" in summaries[0].read_text(encoding="utf-8")
