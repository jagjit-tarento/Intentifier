# ADR-008 — Optional spaCy extract backend

| Field | Value |
|-------|-------|
| **Status** | Accepted — applied (INIT-009 **Done**: remain opt-in) |
| **Date** | 2026-07-29 |
| **Closed** | 2026-07-30 — [Extract-Bakeoff-INIT-INTENTIFIER-009.md](../reports/Extract-Bakeoff-INIT-INTENTIFIER-009.md) |
| **Initiative** | INIT-INTENTIFIER-009 |
| **Deciders** | Intentifier eng |

## Context

ADR-005 / ADR-007 lock **deterministic** extract after classify: schemas + rules / type fillers; LLM fill only on `route=llm`. Regex fillers miss many place/time/contact spans. spaCy NER can recover entities without an always-on LLM, but adds RAM/latency and a heavy optional dependency — unsuitable as an unconditional default on Pi-class targets.

## Decision

1. **Keep classify unchanged** (ADR-002 / ADR-004).
2. **Add `EXTRACT_ENGINE`:** `regex` (default) \| `spacy`.
3. When `spacy`: run `en_core_web_sm` NER (and light deps as needed) inside type fillers for **place**, **clock_or_datetime**, and **contact**; **fallback to existing regex** on miss.
4. **Intent-specific rules** (`navigate_direct`, `distance`, `set_reminder`) stay regex/rule SSOT for this INIT.
5. **Optional dependency** — core tests must pass without spaCy installed; spaCy path skip-or-fail clearly when model missing.
6. **Promote default to spaCy** only after INIT-009 bake-off gates (completeness + latency/RAM); otherwise remain opt-in.

## Consequences

| Positive | Negative / mitigations |
|----------|------------------------|
| Better place/time/contact fill without LLM | Extra RAM/latency — preload + `sm` only |
| Gold-comparable dual engine | NER false positives — regex fallback + gold bake-off |
| CI stays light | Model download is operator setup |

## Alternatives considered

| Alternative | Why not (this INIT) |
|-------------|---------------------|
| Always-on spaCy default | Breaks Pi budget / CI without evidence |
| `md`/`lg`/`trf` | Latency/RAM vs local target |
| spaCy replaces strong rules | Regress risk on already-green gold |
| LLM extract for all slots | Fights ADR-005/007 latency story |

## Related

- Initiative: [INIT-INTENTIFIER-009](../product/INIT-INTENTIFIER-009.md) (**Done** — remain opt-in; default `regex`)
- Bake-off: [Extract-Bakeoff-INIT-INTENTIFIER-009.md](../reports/Extract-Bakeoff-INIT-INTENTIFIER-009.md)
- Follow-on: [ADR-009](ADR-009-extract-reliability.md) / [INIT-INTENTIFIER-010](../product/INIT-INTENTIFIER-010.md) — adds `hybrid` (regex-first) + ASR gold; does not flip default on W0
- Prior: [ADR-005](ADR-005-constrained-arg-extract.md), [ADR-007](ADR-007-assistant-reliability.md)
