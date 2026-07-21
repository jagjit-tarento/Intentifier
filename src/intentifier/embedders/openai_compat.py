"""OpenAI-compatible HTTP embeddings client."""

from __future__ import annotations

import httpx
import numpy as np


class OpenAICompatEmbedder:
    def __init__(
        self,
        model_id: str,
        *,
        api_key: str,
        base_url: str,
        client: httpx.Client | None = None,
    ) -> None:
        if not api_key:
            raise ValueError("api_key is required for OpenAICompatEmbedder")
        self._model_id = model_id
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._client = client or httpx.Client(timeout=60.0)
        self._owns_client = client is None
        self._dim: int | None = None

    @property
    def name(self) -> str:
        return "openai_compat"

    @property
    def model_id(self) -> str:
        return self._model_id

    @property
    def dim(self) -> int:
        if self._dim is None:
            raise RuntimeError("dim unknown until first embed_texts call")
        return self._dim

    def embed_texts(self, texts: list[str]) -> np.ndarray:
        if not texts:
            dim = self._dim or 0
            return np.zeros((0, dim), dtype=np.float32)

        response = self._client.post(
            f"{self._base_url}/embeddings",
            headers={"Authorization": f"Bearer {self._api_key}"},
            json={"model": self._model_id, "input": texts},
        )
        response.raise_for_status()
        payload = response.json()
        data = sorted(payload["data"], key=lambda row: row["index"])
        matrix = np.asarray([row["embedding"] for row in data], dtype=np.float32)
        self._dim = int(matrix.shape[1])
        return matrix

    def close(self) -> None:
        if self._owns_client:
            self._client.close()
