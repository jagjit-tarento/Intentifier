# ADR-001 — Pluggable Hugging Face and OpenAI-compatible embedders

| Field | Value |
|-------|-------|
| **Status** | Accepted |
| **Date** | 2026-07-21 |
| **Initiative** | INIT-INTENTIFIER-001 |
| **Deciders** | Intentifier eng (Spec PR) |

## Context

Intentifier must benchmark **different embedding models**. Engineers need:

1. **Offline** models from Hugging Face (local CPU / Raspberry Pi), and
2. **Online** models via an HTTP embeddings API (OpenAI or compatible local servers).

Swapping models must be a configuration change (`.env`), not a rewrite. Precomputed intent centroids are model-specific and must not be mixed across providers.

## Decision

1. Define an **`Embedder` protocol** with `embed_texts(texts: Sequence[str]) -> ndarray[float32]` (batch) and metadata (`name`, `model_id`, `dim`).
2. Ship two implementations in v1:
   - **`HfEmbedder`** — `sentence-transformers` / transformers; loads `EMBEDDING_MODEL` from the Hub (cached locally).
   - **`OpenAICompatEmbedder`** — HTTP `POST {OPENAI_BASE_URL}/embeddings` with `OPENAI_API_KEY`; model = `EMBEDDING_MODEL`.
3. Select implementation via `EMBEDDER=hf|openai_compat`.
4. **Default for v1:** `EMBEDDER=hf`, `EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2` (384-d, small, CPU-friendly).
5. Persist `embedder` + `embedding_model` in artifact `meta.json`; classify refuses mismatched env.

## Consequences

| Positive | Negative / mitigations |
|----------|-------------------------|
| Fair A/B of local vs hosted models | HF first download needs network/disk; document cache dir |
| Same classify path for both | Online path needs API key; verify skips without key |
| RPi-viable default | MiniLM quality may lag larger models — that is the point of benchmarking |
| Future embedders plug in without changing cosine engine | Must re-precompute on every model change |

## Alternatives considered

| Alternative | Why not |
|-------------|---------|
| Chat-LLM hidden states as embeddings | Nonstandard, unstable for benchmarks |
| HF only | Blocks online model comparison |
| OpenAI only | Blocks offline / air-gapped / RPi use |
| Multiple simultaneous models in one process | Out of scope; one active pair per run |

## Related

- [03-data-contracts.md](../product/03-data-contracts.md)
- [ADR-002](ADR-002-centroid-cosine.md)
