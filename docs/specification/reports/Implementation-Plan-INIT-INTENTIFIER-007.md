---
goal: INIT-INTENTIFIER-007 — W6 close-out / ground-spec Done
initiative: INIT-INTENTIFIER-007
status: Closed
date_created: 2026-07-27
updated: 2026-07-29
active_wave: null
source_spec: docs/specification/product/INIT-INTENTIFIER-007.md
feasibility_report: docs/specification/reports/Feasibility-Report-INIT-INTENTIFIER-007.md
adr: docs/specification/adr/ADR-006-confidence-gated-tool-path.md
---

# Implementation plan — INIT-INTENTIFIER-007

**Product lock:** W0–W6 **Done**. Initiative **closed**. Live Cara/LLM HTTP and multi-turn ask-merge remain out of scope (deferred).

**Active slice:** none — latest tip W6 close-out.

| Prior wave | Tip (approx) | Status |
|------------|--------------|--------|
| W0 | `453e440` | **Done** |
| W1 | `0714e10` | **Done** — full-bank schemas |
| W2 | `9e7e243` | **Done** — extract coverage |
| W3 | `d1b8e54` | **Done** — scorer + route TSV |
| W4 | `3476a09` | **Done** — ToolPort direct |
| W5 | `2b662c8` | **Done** — LlmPort + response + TUI |
| W6 | (this PR tip) | **Done** — close-out / ground-spec |

### W6 locked decisions (executed)

| Topic | Decision |
|-------|----------|
| Branch | `feature/INIT-INTENTIFIER-007-w6-closeout` from W5 tip `2b662c8` |
| Product `src/` | **No code changes** |
| S7 verify bar | `VERIFY_HF=0` gate green |
| INIT Status | **Done**; S7 **Met**; Active INIT → none |
| Ground report file | Skipped — alignment in INIT + as-built + READMEs |

### W5 locked decisions (executed — archive)

| Topic | Decision |
|-------|----------|
| FakeLlmPort (Q1A) | Incomplete → ask; complete low-conf → ready same args → ToolPort |
| Direct response (Q2A) | Deterministic template; no LlmPort on direct |
| TUI data (Q3A) | `classify_and_log` → `RouteDecision` |

---

## 1. Requirements (REQ)

| ID | Source | Summary | Wave |
|----|--------|---------|------|
| REQ-W0–W5 | Spec | Product path S1–S6 | **Done** |
| REQ-W6-01…07 | S7 / ground-spec | Status Done; docs scrub; gate; WorkManifest closed | **Done** |

---

## 2. Implementation phases

### Phase W0–W5 — **Done**

Product path complete. S1–S6 Met.

### Phase W6 — Close-out — **Done**

**GOAL-W6:** S7 Met — gate green; INIT Status **Done**; as-built / AGENTS / READMEs / profile aligned; Active INIT → none.

Executed: TASK-W6-01…09 (docs + gate; no `src/`).

---

## 3. Dependencies (DEP)

| ID | Dependency | Blocks |
|----|------------|--------|
| DEP-01 | W5 tip `2b662c8` | W6 close — **satisfied** |
| DEP-02 | W6 Done | Initiative closed — **satisfied** |

---

## 4. Risks (RISK)

| ID | Risk | Mitigation |
|----|------|------------|
| RISK-01 | Stale Planned/Accepted pointers | Grep scrub in W6 PR |
| RISK-02 | HF live expected for Done | Locked VERIFY_HF=0 |

---

## 5. Out of scope (closed deferred)

- Live Cara HTTP / production LLM adapters
- Multi-turn ask → merge → re-check
- Batch screen rich confidence/route UI
- Changing scorer / extract bands

---

## 6. WorkManifest

```yaml
initiative: INIT-INTENTIFIER-007
delivery_model: waves
codebase: Intentifier
status: closed
active_wave: null
waves:
  - id: W0
    tip: "453e440"
    status: done
  - id: W1
    tip: "0714e10"
    status: done
  - id: W2
    tip: "9e7e243"
    status: done
  - id: W3
    tip: "d1b8e54"
    status: done
  - id: W4
    tip: "3476a09"
    status: done
  - id: W5
    title: "[W5] LlmPort + response + TUI"
    branch: feature/INIT-INTENTIFIER-007-w5-llm-tui
    tip: "2b662c8"
    status: done
    depends_on: [W4]
    base: "3476a09"
  - id: W6
    title: "[W6] Close-out / ground-spec"
    branch: feature/INIT-INTENTIFIER-007-w6-closeout
    status: done
    depends_on: [W5]
    base: "2b662c8"
```

---

## 7. Plan check summary

| Check | Status |
|-------|--------|
| P1–P10 | PASS — W6 close executed (docs + gate) |

---

## Revision

| Ver | Date | Notes |
|-----|------|-------|
| 0.1–0.9 | 2026-07-27 | W0–W4 Done |
| 1.0 | 2026-07-27 | **W5 executable plan** — LlmPort + response + TUI; Q1A/Q2A/Q3A locked |
| 1.1 | 2026-07-27 | **W5 Done** — active_wave → W6 (stub) |
| 1.2 | 2026-07-29 | **W6 executable plan** — close-out / ground-spec |
| 1.3 | 2026-07-29 | **W6 Done** — initiative closed; Active INIT → none |
