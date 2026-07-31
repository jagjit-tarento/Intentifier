"""Type-probe classify screen (INIT-INTENTIFIER-002 W2 / INIT-007 W5 / INIT-010 W5)."""

from __future__ import annotations

import re
from dataclasses import dataclass

from textual import on, work
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.screen import Screen
from textual.widgets import Button, Footer, Header, Input, Static

from intentifier.args import ArgSchemaError, load_arg_schemas
from intentifier.classify import ClassifyError
from intentifier.config import ConfigError, Settings
from intentifier.pipeline import classify_and_log, continue_ask_merge_and_log
from intentifier.route import ROUTE_ASK, RouteDecision
from intentifier.tui.format_args import format_args_display
from intentifier.tui.format_latency import format_latency_ms
from intentifier.tui.format_route import format_route_display

# Follow-up that looks like a brand-new probe → abandon sticky ask and re-classify.
_NEW_PROBE = re.compile(
    r"(?i)^\s*(?:(?:hey(?:\s+kara)?|kara|please|can you(?: please)?|could you(?: please)?)"
    r"[,!]?\s+)*"
    r"(?:take me|navigate|drive me|how far|how long|how many|distance|eta|"
    r"play|call|remind|set (?:a |the )?reminder|what's the|what is the|"
    r"route me|head to|go to)\b"
)


@dataclass
class _AskPending:
    original_utterance: str
    decision: RouteDecision


def looks_like_new_probe(text: str) -> bool:
    """True when follow-up should start a fresh classify instead of sticky merge."""
    return bool(_NEW_PROBE.match(text.strip()))


class TypeScreen(Screen[None]):
    """Type a probe string, classify, show result, append runs.tsv.

    When route=ask, the next submit is a sticky ask-merge follow-up (INIT-010 W5).
    A follow-up that looks like a new command re-classifies instead (avoids sticky trap).
    """

    BINDINGS = [
        Binding("escape", "cancel_or_back", "Back", show=True),
        Binding("q", "app.quit", "Quit", show=True),
    ]

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self._ask_pending: _AskPending | None = None

    def compose(self) -> ComposeResult:
        yield Header()
        with Vertical(id="type"):
            yield Static("Type probe", id="type-title")
            yield Input(placeholder="Enter probe text…", id="probe-input")
            with Horizontal(id="type-actions"):
                yield Button("Classify", id="btn-classify", variant="primary")
                yield Button("Cancel ask", id="btn-cancel-ask", variant="default")
            yield Static("Idle", id="type-status")
            with VerticalScroll(id="type-results"):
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
        self.query_one("#btn-cancel-ask", Button).display = False
        self.query_one("#probe-input", Input).focus()

    def action_cancel_or_back(self) -> None:
        if self._ask_pending is not None:
            self._cancel_ask()
            return
        self.app.pop_screen()

    def action_pop_screen(self) -> None:
        self._clear_ask_pending()
        self.app.pop_screen()

    def _clear_ask_pending(self) -> None:
        self._ask_pending = None
        probe = self.query_one("#probe-input", Input)
        probe.placeholder = "Enter probe text…"
        self.query_one("#btn-classify", Button).label = "Classify"
        cancel = self.query_one("#btn-cancel-ask", Button)
        cancel.display = False

    def _cancel_ask(self) -> None:
        self._clear_ask_pending()
        self.query_one("#type-status", Static).update(
            "Ask cancelled — type a new probe and Classify"
        )
        self.query_one("#probe-input", Input).focus()
        self.notify("Ask cancelled", severity="information")

    def _enter_ask_pending(self, original: str, decision: RouteDecision) -> None:
        self._ask_pending = _AskPending(original_utterance=original, decision=decision)
        probe = self.query_one("#probe-input", Input)
        probe.value = ""
        probe.placeholder = "Enter follow-up for missing slots…"
        self.query_one("#btn-classify", Button).label = "Submit follow-up"
        self.query_one("#btn-cancel-ask", Button).display = True
        self.query_one("#type-status", Static).update(
            "Awaiting follow-up for missing slots… (Cancel ask / Esc to start over)"
        )
        probe.focus()

    @on(Button.Pressed, "#btn-classify")
    def on_classify_pressed(self) -> None:
        self._submit()

    @on(Button.Pressed, "#btn-cancel-ask")
    def on_cancel_ask_pressed(self) -> None:
        self._cancel_ask()

    @on(Input.Submitted, "#probe-input")
    def on_probe_submitted(self) -> None:
        self._submit()

    def _submit(self) -> None:
        text = self.query_one("#probe-input", Input).value
        if not text or not text.strip():
            self.query_one("#type-status", Static).update("Error: probe text must be non-empty")
            self.notify("Probe text must be non-empty", severity="error")
            return
        stripped = text.strip()
        if self._ask_pending is not None:
            # New command typed while stuck in ask → fresh classify (not sticky merge).
            if looks_like_new_probe(stripped):
                self._clear_ask_pending()
                self.query_one("#type-status", Static).update("New probe detected — classifying…")
                self._classify_worker(stripped)
                return
            self.query_one("#type-status", Static).update("Merging follow-up…")
            pending = self._ask_pending
            self._followup_worker(pending, stripped)
            return
        self.query_one("#type-status", Static).update("Classifying…")
        self._classify_worker(stripped)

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
                    "type",
                    session.settings,
                    embedder=session.embedder,
                    bundle=session.bundle,
                    artifacts_dir=session.artifacts_dir,
                    intents_path=session.intents_path,
                    nlp=session.nlp,
                )
            else:
                decision = classify_and_log(text, "type", Settings.load())
        except (ClassifyError, ConfigError, OSError, ValueError) as exc:
            self.app.call_from_thread(self._show_error, str(exc))
            return
        self.app.call_from_thread(self._show_prediction, decision, text)

    @work(thread=True, exclusive=True)
    def _followup_worker(self, pending: _AskPending, follow_up: str) -> None:
        try:
            from intentifier.tui.app import IntentifierApp

            app = self.app
            assert isinstance(app, IntentifierApp)
            session = app.session
            if session is not None:
                decision = continue_ask_merge_and_log(
                    pending.decision,
                    pending.original_utterance,
                    follow_up,
                    "type",
                    session.settings,
                    nlp=session.nlp,
                )
            else:
                decision = continue_ask_merge_and_log(
                    pending.decision,
                    pending.original_utterance,
                    follow_up,
                    "type",
                    Settings.load(),
                )
        except (ClassifyError, ConfigError, OSError, ValueError) as exc:
            self.app.call_from_thread(self._show_error, str(exc))
            return
        # One follow-up max — always clear pending after merge.
        self.app.call_from_thread(self._show_followup_result, decision)

    def _show_followup_result(self, decision: RouteDecision) -> None:
        self._clear_ask_pending()
        self._render_decision(decision)
        self.query_one("#type-status", Static).update("Done")

    def _show_prediction(self, decision: RouteDecision, original_text: str) -> None:
        self._render_decision(decision)
        if decision.route == ROUTE_ASK:
            self._enter_ask_pending(original_text, decision)
        else:
            self._clear_ask_pending()
            self.query_one("#type-status", Static).update("Done")

    def _render_decision(self, decision: RouteDecision) -> None:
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

    def _show_error(self, message: str) -> None:
        self.query_one("#type-status", Static).update(f"Error: {message}")
        self.notify(message, severity="error")
