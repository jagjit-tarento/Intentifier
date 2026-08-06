"""In-repo FakeLlmPort for Done (INIT-007/008; INIT-012 W5 scripted repair)."""

from __future__ import annotations

from dataclasses import dataclass, field

from intentifier.args.types import ArgsResult
from intentifier.classify import Prediction
from intentifier.llm.repair import validate_structured_repair
from intentifier.llm.types import RepairDecision
from intentifier.response import format_ask_message, format_knowledge_phrase, format_phrase

# INIT-012 W5 scripted structured repairs (normalized utterance → payload).
_SCRIPTED_REPAIRS: dict[str, dict[str, object]] = {
    "play believer": {
        "intent": "music_play",
        "args": {"query": "Believer"},
    },
    "where is whitefield?": {
        "intent": "places_search_text",
        "args": {"query": "Whitefield"},
    },
}


def _normalize(text: str) -> str:
    return " ".join(text.strip().lower().split())


@dataclass
class FakeLlmPort:
    """Scripted `{intent,args}` when known; else incomplete → ask; complete → ready."""

    repair_calls: list[tuple[str, str]] = field(default_factory=list)
    phrase_calls: list[tuple[str, dict[str, str]]] = field(default_factory=list)
    knowledge_calls: list[tuple[str, str]] = field(default_factory=list)

    def repair_or_decide(
        self,
        text: str,
        prediction: Prediction,
        args_result: ArgsResult,
    ) -> RepairDecision:
        self.repair_calls.append((text, prediction.intent_id))
        scripted = _SCRIPTED_REPAIRS.get(_normalize(text))
        if scripted is not None:
            intent = str(scripted["intent"])
            raw_args = scripted["args"]
            assert isinstance(raw_args, dict)
            args = {str(k): str(v) for k, v in raw_args.items()}
            return validate_structured_repair(intent_id=intent, args=args)
        if args_result.missing_required:
            return RepairDecision(
                args_result=args_result,
                ready=False,
                ask_message=format_ask_message(
                    args_result.missing_required,
                    args_result.place_candidates,
                ),
            )
        return RepairDecision(args_result=args_result, ready=True, ask_message=None)

    def phrase(self, cara_action: str, args: dict[str, str], tool_result: dict) -> str:
        self.phrase_calls.append((cara_action, dict(args)))
        return format_phrase(cara_action, args, tool_result)

    def phrase_knowledge(
        self,
        text: str,
        prediction: Prediction,
        args_result: ArgsResult,
    ) -> str:
        self.knowledge_calls.append((text, prediction.intent_id))
        return format_knowledge_phrase(prediction.intent_id, dict(args_result.args), text)

    @property
    def repair_call_count(self) -> int:
        return len(self.repair_calls)

    @property
    def phrase_call_count(self) -> int:
        return len(self.phrase_calls)

    @property
    def knowledge_call_count(self) -> int:
        return len(self.knowledge_calls)
