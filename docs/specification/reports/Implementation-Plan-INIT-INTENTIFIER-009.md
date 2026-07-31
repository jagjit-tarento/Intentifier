---
goal: INIT-INTENTIFIER-009 — optional spaCy extract backend
initiative: INIT-INTENTIFIER-009
status: Done
date_created: 2026-07-29
updated: 2026-07-30
active_wave: none
source_spec: docs/specification/product/INIT-INTENTIFIER-009.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-009.md
adr: docs/specification/adr/ADR-008-optional-spacy-extract.md
---

# Implementation plan — INIT-INTENTIFIER-009

**Branch:** `feature/implementing-spaCy-basic`  
**W1 tip:** `a7af5c8` — Deliver INIT-INTENTIFIER-009 W1 optional spaCy extract wiring.  
**W2 tip:** `dd901e3` — dual-engine `verify_extract_bakeoff` + [Extract-Bakeoff-INIT-INTENTIFIER-009.md](Extract-Bakeoff-INIT-INTENTIFIER-009.md)  
**W3 tip:** `34971cf` — RuntimeSession soft-warm `nlp` + as-built/docs (S4 Met).  
**W4 tip:** pending commit — remain opt-in + ground-spec close (S5 Met).

| Wave | Status | Tip / note |
|------|--------|------------|
| W0 | **Done** | Spec + ADR-008 |
| W1 | **Done** | Config + SpacyNlp + fillers + gated units @ `a7af5c8` |
| W2 | **Done** | Dual-engine extract bake-off; S3 Met @ `dd901e3` |
| W3 | **Done** | RuntimeSession spaCy soft-warm + as-built/docs; S4 Met @ `34971cf` |
| W4 | **Done** | Remain opt-in + ground-spec + close; S5 Met |

### W4 locked decisions (applied)

| Topic | Decision |
|-------|----------|
| Product decision | **Remain opt-in** — default `EXTRACT_ENGINE=regex` |
| Rationale | Place/clock completeness Δ = **−1.89 pp**; promote gate requires completeness↑ |
| Latency / RSS | Not gating — unused for remain-opt-in |
| Code | No `src/` changes |

---

## Requirements (REQ) — all Done

| ID | Wave | Status |
|----|------|--------|
| REQ-W0 … REQ-W4 | W0–W4 | **Done** — S1–S5 Met |

## Phase W4 — Close — **Done**

| Task | Status |
|------|--------|
| TASK-W4-01 | **Done** — bake-off Decision remain opt-in |
| TASK-W4-02 | **Done** — INIT Status Done / S5 Met |
| TASK-W4-03 | **Done** — ADR-008 close note |
| TASK-W4-04 | **Done** — as-built Done |
| TASK-W4-05 | **Done** — AGENTS Active none |
| TASK-W4-06 | **Done** — service profile + tests README |
| TASK-W4-07 | **Done** — this plan |
| TASK-W4-08 | **Done** — `make check` + `make test` |

**S5 Met** — remain opt-in documented; INIT Done; gates green.

## Out of scope (closed)

- spaCy as default; RSS promote gates; ASR gold; larger models; classify changes; live Cara; ask-merge

## Plan check summary

| Check | Status |
|-------|--------|
| P1–P10 | PASS (W4 docs-only close) |

**Initiative closed.** No further waves.
