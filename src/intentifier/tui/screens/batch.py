"""Batch classify screen (INIT-INTENTIFIER-002 W4)."""

from __future__ import annotations

from pathlib import Path

from textual import on, work
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Vertical
from textual.screen import Screen
from textual.widgets import Button, Footer, Header, Input, Static

from intentifier.batch import (
    OVERALL_ID,
    BatchResult,
    default_gold_path,
    make_run_id,
    run_batch,
)
from intentifier.classify import ClassifyError
from intentifier.config import ConfigError, Settings
from intentifier.data.gold import GoldDataError, GoldMap
from intentifier.data.sentences import SentenceBank, SentenceDataError
from intentifier.pipeline import resolve_path


class BatchScreen(Screen[None]):
    """Run sentence-bank batch with progress and summary display."""

    BINDINGS = [
        Binding("escape", "pop_screen", "Back", show=True),
        Binding("q", "app.quit", "Quit", show=True),
    ]

    def compose(self) -> ComposeResult:
        yield Header()
        with Vertical(id="batch"):
            yield Static("Batch classify", id="batch-title")
            yield Input(
                placeholder="Gold TSV path (optional; blank = default if present)",
                id="gold-path",
            )
            yield Button("Run batch", id="btn-run", variant="primary")
            yield Static("0/0", id="batch-progress")
            yield Static("Idle", id="batch-status")
            yield Static("", id="batch-summary")
            yield Static("", id="batch-summary-path")
        yield Footer()

    def on_mount(self) -> None:
        self.query_one("#btn-run", Button).focus()

    def action_pop_screen(self) -> None:
        self.app.pop_screen()

    @on(Button.Pressed, "#btn-run")
    def on_run_pressed(self) -> None:
        self._start_batch()

    def _resolve_gold_path(self) -> Path | None:
        raw = self.query_one("#gold-path", Input).value.strip()
        if raw:
            return resolve_path(Path(raw))
        return default_gold_path()

    def _start_batch(self) -> None:
        self.query_one("#batch-status", Static).update("Running…")
        self.query_one("#batch-progress", Static).update("0/0")
        self.query_one("#batch-summary", Static).update("")
        self.query_one("#batch-summary-path", Static).update("")
        gold_path = self._resolve_gold_path()
        self._run_batch_worker(gold_path)

    @work(thread=True, exclusive=True)
    def _run_batch_worker(self, gold_path: Path | None) -> None:
        try:
            from intentifier.tui.app import IntentifierApp

            app = self.app
            assert isinstance(app, IntentifierApp)
            session = app.session
            if session is not None:
                settings = session.settings
                artifacts_dir = session.artifacts_dir
                intents_path = session.intents_path
                embedder = session.embedder
                bundle = session.bundle
                nlp = session.nlp
            else:
                settings = Settings.load()
                artifacts_dir = resolve_path(settings.artifacts_dir)
                intents_path = resolve_path(settings.intents_path)
                embedder = None
                bundle = None
                nlp = None

            bank = SentenceBank.load(resolve_path(settings.sentences_path))
            if not bank.sentences:
                raise SentenceDataError(f"Sentence bank is empty: {bank.source_path}")

            gold_map: GoldMap | None = None
            if gold_path is not None:
                if not gold_path.is_file():
                    raise GoldDataError(f"Gold file not found: {gold_path}")
                gold_map = GoldMap.load(gold_path)

            n = len(bank.sentences)
            self.app.call_from_thread(self._update_progress, 0, n)

            def on_progress(i: int, total: int, text: str) -> None:
                self.app.call_from_thread(self._update_progress, i, total)

            result = run_batch(
                bank.sentences,
                settings,
                gold_map=gold_map,
                run_id=make_run_id(),
                artifacts_dir=artifacts_dir,
                intents_path=intents_path,
                embedder=embedder,
                bundle=bundle,
                nlp=nlp,
                on_progress=on_progress,
            )
        except (
            ClassifyError,
            ConfigError,
            GoldDataError,
            SentenceDataError,
            OSError,
            ValueError,
        ) as exc:
            self.app.call_from_thread(self._show_error, str(exc))
            return
        self.app.call_from_thread(self._show_result, result)

    def _update_progress(self, i: int, n: int) -> None:
        self.query_one("#batch-progress", Static).update(f"{i}/{n}")

    def _show_result(self, result: BatchResult) -> None:
        lines: list[str] = []
        for row in result.summary_rows:
            acc = row.accuracy_field if row.accuracy_field != "" else "—"
            lines.append(
                f"{row.intent_id}: count={row.count} correct={row.correct_count} accuracy={acc}"
            )
            if row.intent_id == OVERALL_ID and row.labeled_count > 0:
                lines.append(f"overall_accuracy: {row.accuracy_field}")
        self.query_one("#batch-summary", Static).update("\n".join(lines))
        self.query_one("#batch-summary-path", Static).update(f"summary: {result.summary_path}")
        self.query_one("#batch-progress", Static).update(
            f"{len(result.probes)}/{len(result.probes)}"
        )
        self.query_one("#batch-status", Static).update("Done")

    def _show_error(self, message: str) -> None:
        self.query_one("#batch-status", Static).update(f"Error: {message}")
        self.notify(message, severity="error")
