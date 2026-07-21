# 00 — Service profile (Intentifier)

| Field | Value |
|-------|-------|
| **Name** | Intentifier |
| **Type** | Local CLI tool (Poetry / Python 3.11+) |
| **Purpose** | Benchmark intent identification for a probe string by comparing its embedding to precomputed **per-intent centroids** of example embeddings |
| **Primary users** | Engineers evaluating embedding models and comparison metrics |

## Boundaries

| In scope (INIT-INTENTIFIER-001) | Out of scope (v1) |
|---------------------------------|-------------------|
| Load known intents + examples from file | Web / TUI UI |
| Precompute intent centroid embeddings | Fine-tuning / training classifiers |
| Embed probe via `hf` or `openai_compat` | Metrics beyond cosine distance |
| Classify with cosine distance | Using intent `description` inside the centroid vector |
| CLI: type / select / random / batch from sentence bank | Shipping embedding artifacts in git |
| Tabular run logs + batch summary for model comparison | Multi-tenant HTTP service |

## Runtime

- **Package manager:** Poetry
- **Entry points (planned):** CLI (`intentifier` / `python -m intentifier`) and `scripts/precompute_intent_embeddings.py`
- **Config:** `.env` (see [03-data-contracts.md](03-data-contracts.md))
- **Default embedder:** `EMBEDDER=hf`, model `sentence-transformers/all-MiniLM-L6-v2`

## External dependencies

| Dependency | Role |
|------------|------|
| Hugging Face Hub + `sentence-transformers` | Offline embeddings (`hf`) |
| OpenAI-compatible HTTP API | Online embeddings (`openai_compat`) |
| Local filesystem | Intent/sentence banks, artifacts, results TSV |

## Related

- Initiative: [INIT-INTENTIFIER-001.md](INIT-INTENTIFIER-001.md)
- Data contracts: [03-data-contracts.md](03-data-contracts.md)
- ADRs: [ADR-001](../adr/ADR-001-pluggable-embedders.md), [ADR-002](../adr/ADR-002-centroid-cosine.md)
