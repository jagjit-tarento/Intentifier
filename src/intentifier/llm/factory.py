"""LlmPort factory from Settings."""

from __future__ import annotations

from intentifier.config import Settings
from intentifier.llm.base import LlmPort
from intentifier.llm.fake import FakeLlmPort
from intentifier.llm.openai_compat import OpenAICompatLlmPort


def build_llm_port(settings: Settings) -> LlmPort:
    if settings.llm_port == "fake":
        return FakeLlmPort()
    if settings.llm_port == "openai_compat":
        return OpenAICompatLlmPort(
            model_id=settings.llm_model,
            api_key=settings.openai_api_key,
            base_url=settings.openai_base_url,
        )
    raise ValueError(f"Unsupported LLM_PORT: {settings.llm_port!r}")
