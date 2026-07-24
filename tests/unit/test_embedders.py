"""Embedder unit tests (mocked; no network)."""

from __future__ import annotations

import json
import os

import httpx
import numpy as np
import pytest

from intentifier.config import Settings
from intentifier.embedders.factory import build_embedder
from intentifier.embedders.openai_compat import OpenAICompatEmbedder


def test_openai_compat_embed_texts_mocked() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content.decode())
        assert body["model"] == "text-embedding-3-small"
        assert body["input"] == ["hello", "world"]
        return httpx.Response(
            200,
            json={
                "data": [
                    {"index": 1, "embedding": [0.0, 1.0, 0.0]},
                    {"index": 0, "embedding": [1.0, 0.0, 0.0]},
                ]
            },
        )

    client = httpx.Client(transport=httpx.MockTransport(handler))
    embedder = OpenAICompatEmbedder(
        "text-embedding-3-small",
        api_key="sk-test",
        base_url="https://example.test/v1",
        client=client,
    )
    matrix = embedder.embed_texts(["hello", "world"])
    assert matrix.shape == (2, 3)
    assert np.allclose(matrix[0], [1.0, 0.0, 0.0])
    assert np.allclose(matrix[1], [0.0, 1.0, 0.0])
    assert embedder.dim == 3
    embedder.close()


def test_openai_compat_requires_api_key() -> None:
    with pytest.raises(ValueError, match="api_key"):
        OpenAICompatEmbedder("m", api_key="", base_url="https://example.test/v1")


def test_factory_openai_compat(tmp_path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("EMBEDDER", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    env = tmp_path / ".env"
    env.write_text(
        "\n".join(
            [
                "EMBEDDER=openai_compat",
                "EMBEDDING_MODEL=text-embedding-3-small",
                "COMPARISON_METHOD=cosine_distance",
                "OPENAI_BASE_URL=https://example.test/v1",
                "OPENAI_API_KEY=sk-test",
                "INTENTS_PATH=data/intents.yaml",
                "SENTENCES_PATH=data/sentences.txt",
                "ARTIFACTS_DIR=artifacts",
                "RESULTS_DIR=results",
                "VERIFY_HF=0",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    settings = Settings.load(env)
    embedder = build_embedder(settings)
    assert embedder.name == "openai_compat"
    assert embedder.model_id == "text-embedding-3-small"


def test_hf_embedder_sets_process_env(monkeypatch: pytest.MonkeyPatch) -> None:
    for key in (
        "HF_HUB_DISABLE_PROGRESS_BARS",
        "TQDM_DISABLE",
        "TOKENIZERS_PARALLELISM",
    ):
        monkeypatch.delenv(key, raising=False)

    class FakeModel:
        def encode(self, texts, convert_to_numpy=True):  # noqa: ANN001
            return np.asarray([[0.0, 1.0]], dtype=np.float32)

    monkeypatch.setattr(
        "sentence_transformers.SentenceTransformer",
        lambda model_id: FakeModel(),
    )
    from intentifier.embedders.hf import HfEmbedder

    embedder = HfEmbedder("fake-model")
    assert embedder.dim == 2
    assert os.environ["HF_HUB_DISABLE_PROGRESS_BARS"] == "1"
    assert os.environ["TQDM_DISABLE"] == "1"
    assert os.environ["TOKENIZERS_PARALLELISM"] == "false"
