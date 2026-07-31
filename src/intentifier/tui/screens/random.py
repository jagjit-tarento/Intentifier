"""Random-from-bank classify screen (INIT-INTENTIFIER-002 W3 / INIT-007 W5)."""

from __future__ import annotations

from textual import on, work
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Vertical
from textual.screen import Screen
from textual.widgets import Button, Footer, Header, Input, Static

from intentifier.args import ArgSchemaError, load_arg_schemas
from intentifier.classify import ClassifyError
from intentifier.config import ConfigError, Settings
from intentifier.data.sentences import SentenceBank, SentenceDataError
from intentifier.pipeline import classify_and_log, resolve_path
from intentifier.probes import ProbeError, pick_random
from intentifier.route import RouteDecision
from intentifier.tui.format_args import format_args_display
from intentifier.tui.format_latency import format_latency_ms
from intentifier.tui.format_route import format_route_display


class RandomScreen(Screen[None]):
    """Seeded random probe from the bank, classify, append runs.tsv."""

    BINDINGS = [
        Binding("escape", "pop_screen", "Back", show=True),
        Binding("q", "app.quit", "Quit", show=True),
    ]

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self._bank: SentenceBank | None = None

    def compose(self) -> ComposeResult:
        yield Header()
        with Vertical(id="random"):
            yield Static("Random probe", id="random-title")
            yield Input(placeholder="Seed (integer)…", id="seed-input")
            yield Button("Pick", id="btn-pick")
            yield Static("", id="picked-probe")
            yield Button("Classify", id="btn-classify", variant="primary")
            yield Static("Idle", id="random-status")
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
            self._bank = SentenceBank.load(resolve_path(settings.sentences_path))
        except (ConfigError, SentenceDataError, OSError) as exc:
            self.query_one("#random-status", Static).update(f"Error: {exc}")
            self.notify(str(exc), severity="error")
            return
        if not self._bank.sentences:
            self.query_one("#random-status", Static).update(
                f"Error: Sentence bank is empty: {self._bank.source_path}"
            )
            return
        self.query_one("#seed-input", Input).focus()

    def action_pop_screen(self) -> None:
        self.app.pop_screen()

    def _parse_seed(self) -> int | None:
        raw = self.query_one("#seed-input", Input).value.strip()
        if not raw:
            self.query_one("#random-status", Static).update("Error: seed is required")
            self.notify("Seed is required", severity="error")
            return None
        try:
            return int(raw)
        except ValueError:
            self.query_one("#random-status", Static).update("Error: seed must be an integer")
            self.notify("Seed must be an integer", severity="error")
            return None

    def _resolve_pick(self) -> str | None:
        if self._bank is None or not self._bank.sentences:
            self.query_one("#random-status", Static).update("Error: sentence bank not loaded")
            return None
        seed = self._parse_seed()
        if seed is None:
            return None
        try:
            text = pick_random(self._bank, seed)
        except ProbeError as exc:
            self.query_one("#random-status", Static).update(f"Error: {exc}")
            self.notify(str(exc), severity="error")
            return None
        self.query_one("#picked-probe", Static).update(f"picked: {text}")
        return text

    @on(Button.Pressed, "#btn-pick")
    def on_pick_pressed(self) -> None:
        text = self._resolve_pick()
        if text is not None:
            self.query_one("#random-status", Static).update("Picked (not classified yet)")

    @on(Button.Pressed, "#btn-classify")
    def on_classify_pressed(self) -> None:
        self._submit()

    @on(Input.Submitted, "#seed-input")
    def on_seed_submitted(self) -> None:
        self._submit()

    def _submit(self) -> None:
        text = self._resolve_pick()
        if text is None:
            return
        self.query_one("#random-status", Static).update("Classifying…")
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
                    "random",
                    session.settings,
                    embedder=session.embedder,
                    bundle=session.bundle,
                    artifacts_dir=session.artifacts_dir,
                    intents_path=session.intents_path,
                    nlp=session.nlp,
                )
            else:
                decision = classify_and_log(text, "random", Settings.load())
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
        self.query_one("#random-status", Static).update("Done")

    def _show_error(self, message: str) -> None:
        self.query_one("#random-status", Static).update(f"Error: {message}")
        self.notify(message, severity="error")
