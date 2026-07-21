"""Typer CLI — type / select / random / batch classify + Rich + TSV log."""

from __future__ import annotations

import random
from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console
from rich.table import Table

from intentifier.batch import BatchResult, make_run_id, run_batch
from intentifier.classify import ClassifyError, Prediction, classify
from intentifier.config import ConfigError, Settings
from intentifier.data.gold import GoldDataError, GoldMap
from intentifier.data.sentences import SentenceBank, SentenceDataError
from intentifier.logging_tsv import append_run

app = typer.Typer(
    name="intentifier",
    help="Benchmark intent identification via embedding centroids.",
    no_args_is_help=True,
)
console = Console(stderr=False)
err_console = Console(stderr=True)


class CliError(Exception):
    """User-facing CLI failure."""


def _resolve_path(path: Path) -> Path:
    path = Path(path)
    if path.is_file() or path.is_dir():
        return path
    cwd_candidate = Path.cwd() / path
    if cwd_candidate.is_file() or cwd_candidate.is_dir():
        return cwd_candidate
    return path


def _print_prediction(prediction: Prediction, input_text: str, input_mode: str) -> None:
    table = Table(title="Intentifier classify")
    table.add_column("Field", style="bold")
    table.add_column("Value")
    table.add_row("input_mode", input_mode)
    table.add_row("input_text", input_text)
    table.add_row("predicted_intent", prediction.intent_id)
    table.add_row("distance", f"{prediction.distance:.6f}")
    top3 = "; ".join(f"{iid}:{dist:.6f}" for iid, dist in prediction.top_k)
    table.add_row("top3", top3)
    console.print(table)


def run_classify_and_log(
    text: str,
    input_mode: str,
    settings: Settings,
    *,
    artifacts_dir: Path | None = None,
    intents_path: Path | None = None,
) -> Prediction:
    """Classify probe, print Rich table, append results/runs.tsv."""
    if artifacts_dir is not None:
        art_dir = Path(artifacts_dir)
    else:
        art_dir = _resolve_path(settings.artifacts_dir)
    if intents_path is not None:
        intents = Path(intents_path)
    else:
        intents = _resolve_path(settings.intents_path)

    prediction = classify(
        text,
        settings=settings,
        artifacts_dir=art_dir,
        intents_path=intents,
    )
    _print_prediction(prediction, text, input_mode)
    append_run(
        settings.results_dir,
        embedder=settings.embedder,
        embedding_model=settings.embedding_model,
        comparison_method=settings.comparison_method,
        input_mode=input_mode,
        input_text=text,
        predicted_intent=prediction.intent_id,
        distance=prediction.distance,
        top3_intents=list(prediction.top_k),
        gold_intent="",
        correct="",
    )
    return prediction


def _load_settings() -> Settings:
    try:
        return Settings.load()
    except ConfigError as exc:
        raise CliError(str(exc)) from exc


def _fail(message: str) -> None:
    err_console.print(f"[red]Error:[/red] {message}")
    raise typer.Exit(code=1)


@app.command("type")
def type_cmd(
    text: str = typer.Argument(..., help="Probe string to classify"),
) -> None:
    """Classify a typed probe string."""
    try:
        settings = _load_settings()
        run_classify_and_log(text, "type", settings)
    except (CliError, ClassifyError, ConfigError, OSError, ValueError) as exc:
        _fail(str(exc))


@app.command("select")
def select_cmd(
    index: Annotated[int, typer.Option("--index", help="0-based index into the sentence bank")],
) -> None:
    """Classify a sentence selected by index from the sentence bank."""
    try:
        settings = _load_settings()
        bank = SentenceBank.load(_resolve_path(settings.sentences_path))
        if not bank.sentences:
            raise CliError(f"Sentence bank is empty: {bank.source_path}")
        if index < 0 or index >= len(bank):
            raise CliError(
                f"select --index {index} out of range; "
                f"valid 0..{len(bank) - 1} ({bank.source_path})"
            )
        text = bank.sentences[index]
        run_classify_and_log(text, "select", settings)
    except (CliError, ClassifyError, ConfigError, SentenceDataError, OSError, ValueError) as exc:
        _fail(str(exc))


@app.command("random")
def random_cmd(
    seed: Annotated[int, typer.Option("--seed", help="RNG seed for reproducible pick")],
) -> None:
    """Classify a randomly chosen sentence from the bank (seeded)."""
    try:
        settings = _load_settings()
        bank = SentenceBank.load(_resolve_path(settings.sentences_path))
        if not bank.sentences:
            raise CliError(f"Sentence bank is empty: {bank.source_path}")
        rng = random.Random(seed)
        text = rng.choice(bank.sentences)
        run_classify_and_log(text, "random", settings)
    except (CliError, ClassifyError, ConfigError, SentenceDataError, OSError, ValueError) as exc:
        _fail(str(exc))


def _print_batch_summary(result: BatchResult) -> None:
    table = Table(title=f"Batch summary ({result.run_id})")
    table.add_column("intent_id", style="bold")
    table.add_column("count")
    table.add_column("correct_count")
    table.add_column("accuracy")
    for row in result.summary_rows:
        table.add_row(
            row.intent_id,
            str(row.count),
            str(row.correct_count),
            row.accuracy_field if row.accuracy_field != "" else "—",
        )
    console.print(table)
    console.print(f"Wrote {result.summary_path} ({len(result.probes)} probes)")


def _default_gold_path() -> Path | None:
    for candidate in (Path("data/sentences_gold.tsv"), Path.cwd() / "data" / "sentences_gold.tsv"):
        if candidate.is_file():
            return candidate
    return None


@app.command("batch")
def batch_cmd(
    gold: Annotated[
        Path | None,
        typer.Option(
            "--gold",
            help="Gold TSV (sentence<TAB>intent_id). Default: data/sentences_gold.tsv if present.",
        ),
    ] = None,
    sentences: Annotated[
        Path | None,
        typer.Option(
            "--sentences",
            help="Sentence bank path (default: SENTENCES_PATH from .env)",
        ),
    ] = None,
) -> None:
    """Classify every sentence in the bank; optional gold accuracy + summary TSV."""
    try:
        settings = _load_settings()
        sentences_path = (
            _resolve_path(sentences)
            if sentences is not None
            else _resolve_path(settings.sentences_path)
        )
        bank = SentenceBank.load(sentences_path)
        if not bank.sentences:
            raise CliError(f"Sentence bank is empty: {bank.source_path}")

        gold_path = gold if gold is not None else _default_gold_path()
        gold_map: GoldMap | None = None
        if gold_path is not None:
            resolved_gold = _resolve_path(gold_path)
            if not resolved_gold.is_file():
                raise CliError(f"Gold file not found: {resolved_gold}")
            gold_map = GoldMap.load(resolved_gold)

        result = run_batch(
            bank.sentences,
            settings,
            gold_map=gold_map,
            run_id=make_run_id(),
            artifacts_dir=_resolve_path(settings.artifacts_dir),
            intents_path=_resolve_path(settings.intents_path),
        )
        _print_batch_summary(result)
    except (
        CliError,
        ClassifyError,
        ConfigError,
        GoldDataError,
        SentenceDataError,
        OSError,
        ValueError,
    ) as exc:
        _fail(str(exc))


def main() -> None:
    app()


if __name__ == "__main__":
    main()
