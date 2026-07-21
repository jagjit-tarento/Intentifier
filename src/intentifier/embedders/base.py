"""Embedder protocol."""

from __future__ import annotations

from typing import Protocol, runtime_checkable

import numpy as np


@runtime_checkable
class Embedder(Protocol):
    """Produces float32 embedding matrices for batches of texts."""

    @property
    def name(self) -> str: ...

    @property
    def model_id(self) -> str: ...

    @property
    def dim(self) -> int: ...

    def embed_texts(self, texts: list[str]) -> np.ndarray:
        """Return shape (n, dim) float32."""
        ...
