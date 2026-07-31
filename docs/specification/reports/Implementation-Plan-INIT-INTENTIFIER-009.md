---
goal: INIT-INTENTIFIER-009 — optional spaCy extract backend
initiative: INIT-INTENTIFIER-009
status: Active
date_created: 2026-07-29
updated: 2026-07-29
active_wave: W1
source_spec: docs/specification/product/INIT-INTENTIFIER-009.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-009.md
adr: docs/specification/adr/ADR-008-optional-spacy-extract.md
---

# Implementation plan — INIT-INTENTIFIER-009

**Branch:** `feature/implementing-spaCy-basic`

| Wave | Status | Tip / note |
|------|--------|------------|
| W0 | **Done** | Spec + ADR-008 |
| W1 | **Done** | Config + SpacyNlp + fillers + gated units |
| W2 | Planned | Bake-off |
| W3 | Planned | Session preload + docs |
| W4 | Planned | Close / promote decision |

### W1 locked decisions

| Topic | Decision |
|-------|----------|
| Engine default | `EXTRACT_ENGINE=regex` |
| Model | `en_core_web_sm` |
| Fillers | place, clock_or_datetime, contact — spaCy then regex |
| Strong rules | Unchanged |
| Dep | Poetry group `spacy` + `srsly>=2.5` (py3.13 wheels); project python `>=3.11,<3.15` |

## Phases

### Phase W0 — Spec — **Done**

INIT + ADR + feasibility + this plan.

### Phase W1 — Wiring — **Done**

- Settings + `.env.example`
- `intentifier.args.spacy_nlp` / `spacy_fill` / `engine_ctx`
- Filler hooks + gated unit tests
- Soft fallback to regex if spaCy/model missing
- `make check` / `make test` green

### Phase W2 — Bake-off

Dual-run `tests/fixtures/args_gold.tsv`; report completeness / exact / `extract_ms`.

### Phase W3 — Session + docs

RuntimeSession optional `nlp`; contracts polish; as-built.

### Phase W4 — Close

Ground-spec; promote-or-opt-in; Status Done.
