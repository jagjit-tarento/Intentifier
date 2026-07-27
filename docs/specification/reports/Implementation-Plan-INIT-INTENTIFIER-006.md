---
goal: INIT-INTENTIFIER-006 — W5 close-out / ground-spec Done
initiative: INIT-INTENTIFIER-006
status: Closed
date_created: 2026-07-27
updated: 2026-07-27
active_wave: null
source_spec: docs/specification/product/INIT-INTENTIFIER-006.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-006.md
adr: docs/specification/adr/ADR-005-constrained-arg-extract.md
---

# Implementation plan — INIT-INTENTIFIER-006

**Product lock:** W0–W5 **Done**. Initiative **closed**. Cara / LLM / full-bank schemas remain out of scope (deferred).

**Active slice:** none — latest tip W5 close.

| Prior wave | Tip (approx) | Status |
|------------|--------------|--------|
| W0 | `6b59a4d` | **Done** |
| W1 | `8677db0` | **Done** — schema loaders |
| W2 | `cb9b4b4` | **Done** — extract + gold 60/60 |
| W3 | `6e29af5` | **Done** — `classify_and_extract` + TSV args |
| W4 | `63a7df3` | **Done** — TUI args + missing |
| W5 | (this PR tip) | **Done** — close-out / ground-spec |

### W5 locked decisions (executed)

| Topic | Decision |
|-------|----------|
| Branch | `feature/INIT-INTENTIFIER-006-w5-close` from W4 tip `63a7df3` |
| Product `src/` | **No code changes** |
| S6 verify bar | `VERIFY_HF=0` gate green |
| INIT Status | **Done**; S6 **Met**; Active INIT → none |
| Ground report file | Skipped — alignment in INIT + as-built + READMEs |

---

## 1. Requirements (REQ)

| ID | Source | Summary | Wave |
|----|--------|---------|------|
| REQ-W0–W4 | Spec | Product path S1–S5 | **Done** |
| REQ-W5-01…07 | S6 / ground-spec | Status Done; docs scrub; gate; WorkManifest closed | **Done** |

---

## 2. Implementation phases

### Phase W0–W4 — **Done**

Product path complete. S1–S5 Met.

### Phase W5 — Close-out — **Done**

**GOAL-W5:** S6 Met — gate green; INIT Status **Done**; as-built / AGENTS / READMEs / profile aligned; Active INIT → none.

Executed: TASK-W5-01…10 (docs + gate; no `src/`).

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-01 | W4 tip `63a7df3` | W5 close — **satisfied** |
| DEP-02 | W5 Done | Initiative closed — **satisfied** |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-01 | Stale Planned/Accepted pointers | Grep scrub in W5 PR |
| RISK-02 | HF live expected for Done | Locked VERIFY_HF=0 |

---

## 5. Out of scope (closed deferred)

- Cara tool execute / HTTP / formatter
- LLM slot-fill; full-bank schemas; ask-merge dialogue
- Batch rich arg UI beyond TSV logging

---

## 6. WorkManifest

```yaml
initiative: INIT-INTENTIFIER-006
delivery_model: waves
codebase: Intentifier
status: closed
active_wave: null
waves:
  - id: W0
    tip: "6b59a4d"
    status: done
  - id: W1
    tip: "8677db0"
    status: done
  - id: W2
    tip: "cb9b4b4"
    status: done
  - id: W3
    tip: "6e29af5"
    status: done
  - id: W4
    tip: "63a7df3"
    status: done
  - id: W5
    title: "[W5] Close-out / ground-spec"
    branch: feature/INIT-INTENTIFIER-006-w5-close
    status: done
    depends_on: [W4]
    base: "63a7df3"
```

---

## 7. Plan check summary

| Check | Status | Notes |
|-------|--------|-------|
| P1–P10 | PASS | W5 docs close-out executed |
