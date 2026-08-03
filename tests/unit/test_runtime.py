"""RuntimeSession load + classify bundle reuse (FakeEmbedder — no network)."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from intentifier.artifacts import hash_intents_file, load_artifacts, save_artifacts_from_bank
from intentifier.classify import classify
from intentifier.config import Settings
from intentifier.data.intents import IntentBank
from intentifier.runtime import load_runtime_session

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "intents_mini.yaml"


class FakeEmbedder:
    name = "hf"
    model_id = "fake-mini"
    dim = 4

    def embed_texts(self, texts: list[str]) -> np.ndarray:
        rows = []
        for text in texts:
            seed = sum(ord(c) for c in text) % 97
            rng = np.random.default_rng(seed)
            vec = rng.normal(size=self.dim).astype(np.float32)
            vec /= np.linalg.norm(vec) + 1e-9
            rows.append(vec)
        return np.stack(rows, axis=0)


def _settings(tmp_path: Path, intents: Path, artifacts: Path) -> Settings:
    env = tmp_path / ".env"
    env.write_text(
        "\n".join(
            [
                "EMBEDDER=hf",
                "EMBEDDING_MODEL=fake-mini",
                "COMPARISON_METHOD=cosine_distance",
                "OPENAI_BASE_URL=https://api.openai.com/v1",
                "OPENAI_API_KEY=",
                f"INTENTS_PATH={intents}",
                f"SENTENCES_PATH={tmp_path / 'sentences.txt'}",
                f"ARTIFACTS_DIR={artifacts}",
                f"RESULTS_DIR={tmp_path / 'results'}",
                "VERIFY_HF=0",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    (tmp_path / "sentences.txt").write_text("hello\n", encoding="utf-8")
    (tmp_path / "results").mkdir(parents=True, exist_ok=True)
    return Settings.load(env)


def _prepare_artifacts(tmp_path: Path) -> tuple[Settings, Path, Path]:
    bank = IntentBank.load(FIXTURE)
    artifacts = tmp_path / "artifacts"
    save_artifacts_from_bank(
        artifacts,
        bank=bank,
        embedder=FakeEmbedder(),
        intents_path=FIXTURE,
        intents_hash=hash_intents_file(FIXTURE),
    )
    settings = _settings(tmp_path, FIXTURE, artifacts)
    return settings, artifacts, FIXTURE


def test_load_runtime_session_via_factory(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    settings, artifacts, _intents = _prepare_artifacts(tmp_path)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("intentifier.runtime.build_embedder", lambda s: FakeEmbedder())

    session = load_runtime_session(settings)
    assert session.settings.embedder == "hf"
    assert session.settings.embedding_model == "fake-mini"
    assert session.embedder.model_id == "fake-mini"
    assert session.bundle.centroids.shape[0] > 0
    assert session.artifacts_dir == artifacts
    assert session.intents_path.is_file()
    assert session.nlp is None


def test_load_runtime_session_warms_spacy_when_engine_spacy(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from dataclasses import replace

    settings, _artifacts, _intents = _prepare_artifacts(tmp_path)
    settings = replace(settings, extract_engine="spacy")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("intentifier.runtime.build_embedder", lambda s: FakeEmbedder())
    sentinel = object()
    monkeypatch.setattr("intentifier.runtime.get_spacy_nlp", lambda: sentinel)

    session = load_runtime_session(settings)
    assert session.nlp is sentinel


def test_load_runtime_session_warms_spacy_when_engine_hybrid(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from dataclasses import replace

    settings, _artifacts, _intents = _prepare_artifacts(tmp_path)
    settings = replace(settings, extract_engine="hybrid")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("intentifier.runtime.build_embedder", lambda s: FakeEmbedder())
    sentinel = object()
    monkeypatch.setattr("intentifier.runtime.get_spacy_nlp", lambda: sentinel)

    session = load_runtime_session(settings)
    assert session.nlp is sentinel


def test_load_runtime_session_soft_miss_when_spacy_unavailable(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from dataclasses import replace

    from intentifier.args.spacy_nlp import SpacyUnavailableError

    settings, _artifacts, _intents = _prepare_artifacts(tmp_path)
    settings = replace(settings, extract_engine="spacy")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("intentifier.runtime.build_embedder", lambda s: FakeEmbedder())

    def _boom() -> object:
        raise SpacyUnavailableError("missing model")

    monkeypatch.setattr("intentifier.runtime.get_spacy_nlp", _boom)

    session = load_runtime_session(settings)
    assert session.nlp is None


def test_classify_with_bundle_and_embedder_skips_load_and_build(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    settings, artifacts, intents = _prepare_artifacts(tmp_path)
    monkeypatch.chdir(tmp_path)
    bundle = load_artifacts(artifacts)
    embedder = FakeEmbedder()

    load_calls = {"n": 0}
    build_calls = {"n": 0}

    real_load = load_artifacts

    def counting_load(path: Path):
        load_calls["n"] += 1
        return real_load(path)

    def counting_build(s: Settings):
        build_calls["n"] += 1
        return FakeEmbedder()

    monkeypatch.setattr("intentifier.classify.load_artifacts", counting_load)
    monkeypatch.setattr("intentifier.classify.build_embedder", counting_build)

    prediction = classify(
        "How far is Mysore from here?",
        settings=settings,
        artifacts_dir=artifacts,
        intents_path=intents,
        embedder=embedder,
        bundle=bundle,
    )
    assert prediction.intent_id
    assert load_calls["n"] == 0
    assert build_calls["n"] == 0


def test_classify_without_bundle_still_loads(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    settings, artifacts, intents = _prepare_artifacts(tmp_path)
    monkeypatch.chdir(tmp_path)

    load_calls = {"n": 0}
    real_load = load_artifacts

    def counting_load(path: Path):
        load_calls["n"] += 1
        return real_load(path)

    monkeypatch.setattr("intentifier.classify.load_artifacts", counting_load)

    classify(
        "How far is Mysore from here?",
        settings=settings,
        artifacts_dir=artifacts,
        intents_path=intents,
        embedder=FakeEmbedder(),
    )
    assert load_calls["n"] == 1
