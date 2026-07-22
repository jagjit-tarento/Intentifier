# 00 — Service profile (Intentifier)

| Field | Value |
|-------|-------|
| **Name** | Intentifier |
| **Type** | Local Textual TUI (Poetry / Python 3.11+) |
| **Purpose** | Benchmark intent identification by comparing a probe embedding to precomputed centroids (flat intents today; **capability → intent** hierarchy in INIT-003) |
| **Primary users** | Engineers evaluating embedding models and comparison metrics |

## Boundaries

| In scope | Out of scope |
|----------|--------------|
| Load known intents + examples from file | Web UI |
| Precompute intent centroid embeddings | Fine-tuning / training classifiers |
| Embed probe via `hf` or `openai_compat` | Metrics beyond cosine distance |
| Classify with cosine distance | Using intent `description` inside the centroid vector |
| Capability→intent hierarchy (INIT-003 target) | Soft re-rank / supervised heads (post-003) |
| Textual TUI: type / select / random / batch | **Typer / Click CLI** (removed by INIT-002) |
| Tabular run logs + batch summary (`results/`) | Shipping embedding artifacts in git |
| Library APIs for TUI + tests (`classify`, `run_batch`, …) | Multi-tenant HTTP service |

## Runtime

- **Package manager:** Poetry
- **Entry points:** Textual TUI via `intentifier` / `python -m intentifier` (INIT-002); `scripts/precompute_intent_embeddings.py`
- **Config:** `.env` (see [03-data-contracts.md](03-data-contracts.md))
- **Default embedder:** `EMBEDDER=hf`, model `sentence-transformers/all-MiniLM-L6-v2`

## External dependencies

| Dependency | Role |
|------------|------|
| Hugging Face Hub + `sentence-transformers` | Offline embeddings (`hf`) |
| OpenAI-compatible HTTP API | Online embeddings (`openai_compat`) |
| Textual (+ Rich) | Full-screen TUI (INIT-002) |
| Local filesystem | Intent/sentence banks, artifacts, results TSV |

## Related

- Initiatives: [INIT-INTENTIFIER-001.md](INIT-INTENTIFIER-001.md) (domain path), [INIT-INTENTIFIER-002.md](INIT-INTENTIFIER-002.md) (TUI-only surface), [INIT-INTENTIFIER-003.md](INIT-INTENTIFIER-003.md) (capability→intent — Accepted; runtime from W1)
- Data contracts: [03-data-contracts.md](03-data-contracts.md)
- ADRs: [ADR-001](../adr/ADR-001-pluggable-embedders.md), [ADR-002](../adr/ADR-002-centroid-cosine.md), [ADR-003](../adr/ADR-003-textual-tui.md), [ADR-004](../adr/ADR-004-capability-intent-hierarchy.md) (Accepted)
