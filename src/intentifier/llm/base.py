"""LlmPort protocol (INIT-007 W5; INIT-008 W5 knowledge phrase)."""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from intentifier.args.types import ArgsResult
from intentifier.classify import Prediction
from intentifier.llm.types import RepairDecision


@runtime_checkable
class LlmPort(Protocol):
    """Repair/decide on low-conf path; phrase tool or knowledge results."""

    def repair_or_decide(
        self,
        text: str,
        prediction: Prediction,
        args_result: ArgsResult,
    ) -> RepairDecision: ...

    def phrase(self, cara_action: str, args: dict[str, str], tool_result: dict) -> str: ...

    def phrase_knowledge(
        self,
        text: str,
        prediction: Prediction,
        args_result: ArgsResult,
    ) -> str: ...
