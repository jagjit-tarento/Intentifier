# 00 — Service profile (Intentifier)

| Field | Value |
|-------|-------|
| **Name** | Intentifier |
| **Type** | Local Textual TUI (Poetry / Python 3.11+) |
| **Purpose** | Benchmark intent identification by comparing a probe embedding to precomputed centroids (**capability → intent** hierarchy), observe per-probe **embed / classify latency**, extract **constrained args** + **missing-required**, and (INIT-007) **confidence-gate** tool invoke vs LLM fallback then phrase a user response |
| **Primary users** | Engineers evaluating embedding models and comparison metrics |

## Boundaries

| In scope | Out of scope |
|----------|--------------|
| Load known intents + examples from file | Web UI |
| Precompute intent centroid embeddings | Fine-tuning / training classifiers |
| Embed probe via `hf` or `openai_compat` | Metrics beyond cosine distance |
| Classify with cosine distance | Using intent `description` inside the centroid vector |
| Capability→intent hierarchy (INIT-003) | Soft re-rank / supervised heads (post-003) |
| Embed + classify wall-clock timings (INIT-004) | Latency SLOs / CI fail-on-slow; OTel backends |
| TUI runtime session preload (INIT-005) | Hot-reload embedder without restart |
| Arg schemas + rule extract + missing-required (INIT-006) | — |
| Full-bank schemas + confidence route + ToolPort/LlmPort fakes (INIT-007 **Done**) | Live Cara/LLM **required** for Done |
| Assistant reliability: eval suite, latency bake-off, extract platform, abstain, real LlmPort, Select/Type visibility (INIT-008 **Done**) | Always-on LLM classify; soft ML re-rank head; large embedders that break latency budget |
| Optional spaCy extract backend (INIT-009 **Done** — remain opt-in; default `regex`) | spaCy as unconditional default; `md`/`lg`/`trf` models; spaCy for classify |
| Full-bank extract reliability (INIT-010 **Done** — remain default `regex`; `hybrid` opt-in): ASR gold, structured slots, validators, ask-merge, Pi bake-off | spaCy-first as default; always-on LLM extract; larger spaCy models |
| Indian vernacular readiness (INIT-011 **Done** — W0–W5; S1–S6 Met): dual EN/IN suites; gazetteer + Hinglish frames/cues; remain `regex` | Devanagari; Indic NER as default; localized ask copy; full GeoNames |
| India production NLU (INIT-012 **Accepted** — W0 Done; W1–W5 Planned): hybrid on-device fast path + soft-fail cloud PlaceResolve / LLM repair; open-place suite; encoder bake-off | Always-on LLM classify; always-on cloud geocode; Devanagari; Indic NER default; full GeoNames in git |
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
| OpenAI-compatible HTTP API | Online embeddings (`openai_compat`); optional LLM port later |
| Textual (+ Rich) | Full-screen TUI (INIT-002) |
| Local filesystem | Intent/sentence banks, artifacts, results TSV |

## Related

- Initiatives: [INIT-INTENTIFIER-001.md](INIT-INTENTIFIER-001.md) (domain — Done), [INIT-INTENTIFIER-002.md](INIT-INTENTIFIER-002.md) (TUI — Done), [INIT-INTENTIFIER-003.md](INIT-INTENTIFIER-003.md) (hierarchy — Done), [INIT-INTENTIFIER-004.md](INIT-INTENTIFIER-004.md) (latency — Done), [INIT-INTENTIFIER-005.md](INIT-INTENTIFIER-005.md) (runtime session — Done), [INIT-INTENTIFIER-006.md](INIT-INTENTIFIER-006.md) (arg extract — Done), [INIT-INTENTIFIER-007.md](INIT-INTENTIFIER-007.md) (confidence-gated tool path — **Done**), [INIT-INTENTIFIER-008.md](INIT-INTENTIFIER-008.md) (assistant reliability — **Done**), [INIT-INTENTIFIER-009.md](INIT-INTENTIFIER-009.md) (optional spaCy extract — **Done**, remain opt-in), [INIT-INTENTIFIER-010.md](INIT-INTENTIFIER-010.md) (extract reliability — **Done**), [INIT-INTENTIFIER-011.md](INIT-INTENTIFIER-011.md) (Indian vernacular — **Done**), [INIT-INTENTIFIER-012.md](INIT-INTENTIFIER-012.md) (India production NLU — **Accepted**)
- Data contracts: [03-data-contracts.md](03-data-contracts.md)
- ADRs: [ADR-001](../adr/ADR-001-pluggable-embedders.md), [ADR-002](../adr/ADR-002-centroid-cosine.md), [ADR-003](../adr/ADR-003-textual-tui.md), [ADR-004](../adr/ADR-004-capability-intent-hierarchy.md), [ADR-005](../adr/ADR-005-constrained-arg-extract.md) (Accepted), [ADR-006](../adr/ADR-006-confidence-gated-tool-path.md) (Accepted), [ADR-007](../adr/ADR-007-assistant-reliability.md) (**Accepted**), [ADR-008](../adr/ADR-008-optional-spacy-extract.md) (**Accepted** — applied; remain opt-in), [ADR-009](../adr/ADR-009-extract-reliability.md) (**Accepted**), [ADR-010](../adr/ADR-010-indian-vernacular.md) (**Accepted**), [ADR-011](../adr/ADR-011-india-production-nlu.md) (**Accepted**)
