"""Embedder factory from Settings."""

from __future__ import annotations

from intentifier.config import Settings
from intentifier.embedders.base import Embedder
from intentifier.embedders.hf import HfEmbedder
from intentifier.embedders.openai_compat import OpenAICompatEmbedder


def build_embedder(settings: Settings) -> Embedder:
    if settings.embedder == "hf":
        return HfEmbedder(settings.embedding_model)
    if settings.embedder == "openai_compat":
        return OpenAICompatEmbedder(
            settings.embedding_model,
            api_key=settings.openai_api_key,
            base_url=settings.openai_base_url,
        )
    raise ValueError(f"Unsupported embedder: {settings.embedder!r}")
