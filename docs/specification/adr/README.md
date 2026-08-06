# Architecture Decision Records

Accepted decisions for Intentifier. Index only; each ADR is a separate file.

| ADR | Title | Status |
|-----|-------|--------|
| [ADR-001](ADR-001-pluggable-embedders.md) | Pluggable Hugging Face and OpenAI-compatible embedders | Accepted |
| [ADR-002](ADR-002-centroid-cosine.md) | Example centroids + cosine distance classification | Accepted |
| [ADR-003](ADR-003-textual-tui.md) | Textual TUI replaces Typer CLI | Accepted |
| [ADR-004](ADR-004-capability-intent-hierarchy.md) | Capability → intent hierarchical classification | Accepted |
| [ADR-005](ADR-005-constrained-arg-extract.md) | Constrained arg extract after classify | Accepted |
| [ADR-006](ADR-006-confidence-gated-tool-path.md) | Confidence-gated tool / LLM path | Accepted |
| [ADR-007](ADR-007-assistant-reliability.md) | Assistant reliability (latency-aware) | Accepted |
| [ADR-008](ADR-008-optional-spacy-extract.md) | Optional spaCy extract backend | Accepted — applied (INIT-009 Done; remain opt-in) |
| [ADR-009](ADR-009-extract-reliability.md) | Full-bank extract reliability (regex-first / hybrid / ask-merge) | Accepted (INIT-010) |
| [ADR-010](ADR-010-indian-vernacular.md) | Indian vernacular readiness (Latin Hinglish; gazetteer + frames) | Accepted (INIT-011) |
| [ADR-011](ADR-011-india-production-nlu.md) | India production NLU (hybrid on-device + soft-fail cloud) | Accepted (INIT-012) |

New ADRs require `/spec-technical-review` (or equivalent PE review) on the Spec / wave PR that introduces them.
