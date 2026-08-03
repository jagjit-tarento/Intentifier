"""Select-from-bank classify screen (INIT-INTENTIFIER-002 W3 / INIT-007 W5)."""

from __future__ import annotations

from pathlib import Path

from textual import on, work
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Vertical, VerticalScroll
from textual.screen import Screen
from textual.widgets import Button, Footer, Header, OptionList, Static
from textual.widgets.option_list import Option

from intentifier.args import ArgSchemaError, load_arg_schemas
from intentifier.classify import ClassifyError
from intentifier.config import ConfigError, Settings
from intentifier.data.sentences import SentenceBank, SentenceDataError
from intentifier.pipeline import classify_and_log, resolve_path
from intentifier.probes import ProbeError, pick_by_index
from intentifier.route import RouteDecision
from intentifier.tui.format_args import format_args_display
from intentifier.tui.format_latency import format_latency_ms
from intentifier.tui.format_route import format_route_display


class SelectScreen(Screen[None]):
    """Pick a sentence from the bank, classify, append runs.tsv."""

    BINDINGS = [
        Binding("escape", "pop_screen", "Back", show=True),
        Binding("q", "app.quit", "Quit", show=True),
    ]

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self._sentences: tuple[str, ...] = ()

    def compose(self) -> ComposeResult:
        yield Header()
        with Vertical(id="select"):
            yield Static("Select probe", id="select-title")
            yield OptionList(id="sentence-list")
            yield Button("Classify", id="btn-classify", variant="primary")
            yield Static("Idle", id="select-status")
            with VerticalScroll(id="select-results"):
                yield Static("", id="result-capability")
                yield Static("", id="result-capability-distance")
                yield Static("", id="result-intent")
                yield Static("", id="result-distance")
                yield Static("", id="result-embed-ms")
                yield Static("", id="result-classify-ms")
                yield Static("", id="result-args")
                yield Static("", id="result-missing")
                yield Static("", id="result-confidence")
                yield Static("", id="result-route")
                yield Static("", id="result-outcome")
                yield Static("", id="result-response")
                yield Static("", id="result-top3")
        yield Footer()

    def on_mount(self) -> None:
        try:
            settings = Settings.load()
            bank = SentenceBank.load(resolve_path(settings.sentences_path))
        except (ConfigError, SentenceDataError, OSError) as exc:
            self.query_one("#select-status", Static).update(f"Error: {exc}")
            self.notify(str(exc), severity="error")
            return
        if not bank.sentences:
            self.query_one("#select-status", Static).update(
                f"Error: Sentence bank is empty: {bank.source_path}"
            )
            return
        self._sentences = bank.sentences
        option_list = self.query_one("#sentence-list", OptionList)
        option_list.add_options(Option(text, id=str(i)) for i, text in enumerate(bank.sentences))
        option_list.highlighted = 0
        option_list.focus()

    def action_pop_screen(self) -> None:
        self.app.pop_screen()

    @on(Button.Pressed, "#btn-classify")
    def on_classify_pressed(self) -> None:
        self._submit()

    def _submit(self) -> None:
        option_list = self.query_one("#sentence-list", OptionList)
        idx = option_list.highlighted
        if idx is None or not self._sentences:
            self.query_one("#select-status", Static).update(
                "Error: select a sentence from the list"
            )
            self.notify("Select a sentence from the list", severity="error")
            return
        try:
            bank = SentenceBank(sentences=self._sentences, source_path=Path("."))
            text = pick_by_index(bank, idx)
        except ProbeError as exc:
            self.query_one("#select-status", Static).update(f"Error: {exc}")
            self.notify(str(exc), severity="error")
            return
        self.query_one("#select-status", Static).update("Classifying…")
        self._classify_worker(text)

    @work(thread=True, exclusive=True)
    def _classify_worker(self, text: str) -> None:
        try:
            from intentifier.tui.app import IntentifierApp

            app = self.app
            assert isinstance(app, IntentifierApp)
            session = app.session
            if session is not None:
                decision = classify_and_log(
                    text,
                    "select",
                    session.settings,
                    embedder=session.embedder,
                    bundle=session.bundle,
                    artifacts_dir=session.artifacts_dir,
                    intents_path=session.intents_path,
                    nlp=session.nlp,
                )
            else:
                decision = classify_and_log(text, "select", Settings.load())
        except (ClassifyError, ConfigError, OSError, ValueError) as exc:
            self.app.call_from_thread(self._show_error, str(exc))
            return
        self.app.call_from_thread(self._show_prediction, decision)

    def _show_prediction(self, decision: RouteDecision) -> None:
        prediction = decision.prediction
        args_result = decision.args_result
        self.query_one("#result-capability", Static).update(
            f"predicted_capability: {prediction.capability_id}"
        )
        self.query_one("#result-capability-distance", Static).update(
            f"capability_distance: {prediction.capability_distance:.6f}"
        )
        self.query_one("#result-intent", Static).update(f"predicted_intent: {prediction.intent_id}")
        self.query_one("#result-distance", Static).update(f"distance: {prediction.distance:.6f}")
        self.query_one("#result-embed-ms", Static).update(
            f"embed_ms: {format_latency_ms(prediction.embed_ms)}"
        )
        self.query_one("#result-classify-ms", Static).update(
            f"classify_ms: {format_latency_ms(prediction.classify_ms)}"
        )
        schema = None
        try:
            schema = load_arg_schemas().for_intent(args_result.intent_id)
        except (ArgSchemaError, OSError, ValueError):
            schema = None
        args_line, missing_line = format_args_display(args_result, schema=schema)
        self.query_one("#result-args", Static).update(args_line)
        self.query_one("#result-missing", Static).update(missing_line)
        conf_line, route_line, outcome_line, response_line = format_route_display(decision)
        self.query_one("#result-confidence", Static).update(conf_line)
        self.query_one("#result-route", Static).update(route_line)
        self.query_one("#result-outcome", Static).update(outcome_line)
        self.query_one("#result-response", Static).update(response_line)
        top3 = "; ".join(f"{iid}:{dist:.6f}" for iid, dist in prediction.top_k)
        self.query_one("#result-top3", Static).update(f"top3: {top3}")
        self.query_one("#select-status", Static).update("Done")

    def _show_error(self, message: str) -> None:
        self.query_one("#select-status", Static).update(f"Error: {message}")
        self.notify(message, severity="error")
