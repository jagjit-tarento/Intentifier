"""LlmPort factory from Settings."""

from __future__ import annotations

from intentifier.config import Settings
from intentifier.llm.base import LlmPort
from intentifier.llm.fake import FakeLlmPort


def build_llm_port(settings: Settings) -> LlmPort:
    if settings.llm_port == "fake":
        return FakeLlmPort()
    raise ValueError(f"Unsupported LLM_PORT: {settings.llm_port!r}")
