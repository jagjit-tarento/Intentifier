"""Hugging Face / sentence-transformers embedder."""

from __future__ import annotations

import os

import numpy as np


def _prepare_hf_process_env() -> None:
    """Avoid hub/tqdm multiprocessing spawn under Textual (macOS fds_to_keep)."""
    os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
    os.environ.setdefault("TQDM_DISABLE", "1")
    os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")


class HfEmbedder:
    def __init__(self, model_id: str) -> None:
        _prepare_hf_process_env()
        from sentence_transformers import SentenceTransformer

        self._model_id = model_id
        self._model = SentenceTransformer(model_id)
        # Probe dimension once.
        probe = self._model.encode(["dimension probe"], convert_to_numpy=True)
        self._dim = int(np.asarray(probe).shape[-1])

    @property
    def name(self) -> str:
        return "hf"

    @property
    def model_id(self) -> str:
        return self._model_id

    @property
    def dim(self) -> int:
        return self._dim

    def embed_texts(self, texts: list[str]) -> np.ndarray:
        if not texts:
            return np.zeros((0, self._dim), dtype=np.float32)
        vectors = self._model.encode(texts, convert_to_numpy=True)
        return np.asarray(vectors, dtype=np.float32)
